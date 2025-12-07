import streamlit as st
import os
import time
import re
import json
import io
from dotenv import load_dotenv
from gtts import gTTS

# LangChain Imports
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_community.vectorstores import FAISS
from langchain.text_splitter import CharacterTextSplitter
from langchain.chains import RetrievalQA

# --- 1. SETUP PAGE CONFIG ---
st.set_page_config(
    page_title="Credika GenAI Assistant",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --- 2. LOAD CREDENTIALS ---
load_dotenv()
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")

if not GOOGLE_API_KEY:
    st.error("⚠️ API Key missing! Please check your .env file.")
    st.stop()

# --- 3. ENHANCED MOCK API (Comprehensive Actions) ---
class MockBankAPI:
    """
    Simulates a Core Banking System for OneCard.
    Stores user session state to allow multi-turn transactional logic.
    """
    def __init__(self):
        # Initialize session state to simulate a real database
        if "user_data" not in st.session_state:
            st.session_state.user_data = {
                "name": "Rahul Sharma",
                "card_number": "XXXX XXXX XXXX 8821",
                "balance": 45230.00,
                "limit": 100000.00,
                "reward_points": 4850,
                "due_date": "Dec 15, 2024",
                "min_due": 2261.50,
                "transactions": [
                    {"id": 1, "merchant": "Amazon India", "amount": 4500.00, "date": "2024-11-28", "emi_eligible": True, "category": "Shopping"},
                    {"id": 2, "merchant": "Uber Rides", "amount": 450.00, "date": "2024-11-30", "emi_eligible": False, "category": "Travel"},
                    {"id": 3, "merchant": "Swiggy", "amount": 850.00, "date": "2024-12-01", "emi_eligible": False, "category": "Food"},
                    {"id": 4, "merchant": "Big Basket", "amount": 3200.00, "date": "2024-12-03", "emi_eligible": True, "category": "Groceries"},
                ],
                "emi_active": [],
                "autopay_enabled": False,
                "card_status": "active"
            }

    def get_balance(self) -> str:
        """Returns formatted balance and due information."""
        data = st.session_state.user_data
        return f"""💳 **Account Summary**
        
Outstanding Balance: ₹{data['balance']:,.2f}
Credit Limit: ₹{data['limit']:,.2f}
Available Credit: ₹{data['limit'] - data['balance']:,.2f}

📅 Payment Due Date: {data['due_date']}
Minimum Due: ₹{data['min_due']:,.2f}
Total Due: ₹{data['balance']:,.2f}"""

    def pay_bill(self, amount: float) -> str:
        """Process bill payment and update state."""
        if amount <= 0:
            return "❌ Invalid amount. Please enter a positive value."
        
        data = st.session_state.user_data
        if amount > data['balance']:
            return f"⚠️ Payment amount (₹{amount:,.2f}) exceeds outstanding balance (₹{data['balance']:,.2f}). Processing payment for outstanding balance only."
        
        data['balance'] -= amount
        new_bal = data['balance']
        return f"""✅ **Payment Successful!**
        
Amount Paid: ₹{amount:,.2f}
New Balance: ₹{new_bal:,.2f}
Available Credit: ₹{data['limit'] - new_bal:,.2f}

Thank you for your payment! 🎉"""

    def block_card(self, reason: str = "lost") -> str:
        """Simulates card blocking logic."""
        data = st.session_state.user_data
        data['card_status'] = "blocked"
        return f"""🚨 **Security Alert**

Card ending in 8821 has been temporarily blocked.
Reason: {reason.title()}

A replacement card will be dispatched within 3-5 business days.
Your virtual card remains active for online transactions.

Need immediate assistance? Call: 1800-XXX-XXXX"""

    def get_reward_points(self) -> str:
        """Returns reward points balance and value."""
        points = st.session_state.user_data['reward_points']
        value = points * 0.10 # 1 point = ₹0.10
        return f"""🎁 **Reward Points Summary**

Total Points: {points:,}
Cash Value: ₹{value:,.2f}

Earn 5X rewards on your top 2 spending categories!
Redeem points for cashback or statement credit."""

    def redeem_rewards(self, points: int) -> str:
        """Redeem reward points for cashback."""
        data = st.session_state.user_data
        available = data['reward_points']
        
        if points > available:
            return f"❌ Insufficient points. Available: {available:,} points"
        
        if points < 500:
            return "❌ Minimum redemption: 500 points"
        
        cashback = points * 0.10
        data['reward_points'] -= points
        data['balance'] -= cashback
        
        return f"""✅ **Redemption Successful!**

Points Redeemed: {points:,}
Cashback Applied: ₹{cashback:,.2f}
Remaining Points: {data['reward_points']:,}
New Balance: ₹{data['balance']:,.2f}"""

    def get_transactions(self, days: int = 30) -> str:
        """Returns recent transaction history."""
        txns = st.session_state.user_data['transactions']
        
        result = f"📊 **Recent Transactions (Last {days} days)**\n\n"
        for txn in txns:
            result += f"• {txn['date']} | {txn['merchant']}\n"
            result += f"  ₹{txn['amount']:,.2f} | {txn['category']}\n\n"
        
        return result

    def convert_to_emi(self, transaction_id: int, tenure: int = 3) -> str:
        """Convert eligible transaction to EMI."""
        txns = st.session_state.user_data['transactions']
        txn = next((t for t in txns if t['id'] == transaction_id), None)
        
        if not txn:
            return "❌ Transaction not found."
        
        if not txn['emi_eligible']:
            return f"❌ Transaction of ₹{txn['amount']:,.2f} at {txn['merchant']} is not eligible for EMI conversion. (Minimum: ₹2,500)"
        
        amount = txn['amount']
        processing_fee = amount * 0.01 # 1% processing fee
        total = amount + processing_fee
        monthly_emi = total / tenure
        
        emi_data = {
            "transaction_id": transaction_id,
            "merchant": txn['merchant'],
            "amount": amount,
            "tenure": tenure,
            "monthly_emi": monthly_emi,
            "processing_fee": processing_fee
        }
        st.session_state.user_data['emi_active'].append(emi_data)
        
        return f"""✅ **EMI Conversion Successful!**

Transaction: {txn['merchant']}
Amount: ₹{amount:,.2f}
Tenure: {tenure} months
Monthly EMI: ₹{monthly_emi:,.2f}
Processing Fee: ₹{processing_fee:,.2f} (1%)

First EMI will be charged in your next billing cycle."""

    def enable_autopay(self) -> str:
        """Enable auto-payment for bills."""
        st.session_state.user_data['autopay_enabled'] = True
        return """✅ **AutoPay Enabled!**

Your total due amount will be automatically debited from your linked bank account on the due date.

You can disable this anytime from Settings."""

# Initialize API
api = MockBankAPI()

# --- 4. COMPREHENSIVE KNOWLEDGE BASE ---
ONECARD_KNOWLEDGE = """
=== ONECARD CREDIT CARD KNOWLEDGE BASE ===

## ACCOUNT & ONBOARDING
- OneCard offers India's best metal credit card with lifetime free benefits
- Digital onboarding process takes less than 5 minutes
- Minimum age requirement: 18 years
- Required documents: PAN card, Aadhaar, and income proof
- Partner banks: SBM Bank, Federal Bank, BOB Financial, CSB Bank, Indian Bank, South Indian Bank
- Instant virtual card available in the OneCard app immediately after approval
- Physical metal card delivered within 7-10 business days
- Secured credit card option available (backed by Fixed Deposit)
- No joining fee, no annual fee - completely lifetime free

## CARD DELIVERY & ACTIVATION
- Metal credit card shipped via courier with tracking
- Delivery timeline: 7-10 business days to metro cities, 10-15 days to other locations
- Virtual card active immediately - use for online transactions
- Physical card activation: Use OneCard app or call customer care
- Card activation required before first physical transaction
- International usage can be enabled/disabled instantly via app
- Contactless payments supported (tap to pay)

## TRANSACTION & REWARDS
- Earn 5X reward points on your top 2 spending categories every month
- 1 reward point for every ₹50 spent on other categories
- Fractional reward points credited (no rounding down)
- Reward points never expire
- Real-time transaction notifications via app
- Merchant category tracking in app dashboard
- Transaction disputes can be raised within 60 days
- Temporary card lock/unlock feature available
- Spending analytics and category-wise breakdown

## EMI & FINANCING
- Convert transactions above ₹2,500 into Easy EMI
- EMI tenure options: 3, 6, 9, 12, 18, 24 months
- Processing fee: 1% of transaction amount
- Foreclosure charges: 3% of outstanding EMI amount
- No documentation required for EMI conversion
- EMI can be converted within 30 days of transaction
- View all active EMIs in the app dashboard
- Pre-approved personal loan offers available

## BILL & STATEMENT
- Monthly statements generated on the same date every month
- Statement available in app and sent via email
- Interest-free period: Up to 48 days from transaction date
- Interest rate on unpaid balance: 3.75% per month (45% per annum)
- Minimum amount due: 5% of outstanding balance
- Grace period: 3 days after due date without penalty
- Download statements for last 24 months
- GST invoices available for corporate cards

## REPAYMENTS
- Multiple payment options: UPI, Net Banking, Debit Card, NEFT/RTGS
- Instant credit for UPI and Net Banking payments
- AutoPay facility available (auto-debit on due date)
- Pay via OneCard app for instant credit
- Minimum payment: ₹100 or 5% of outstanding (whichever is higher)
- Partial payments accepted anytime
- Overlimit transactions blocked automatically
- Payment reversals processed within 7 working days

## REWARD POINTS & REDEMPTION
- 1 reward point = ₹0.10 redemption value
- Minimum redemption: 500 points (₹50)
- Redeem as cashback to outstanding balance
- Redeem for gift vouchers from 50+ brands
- Points can be redeemed in multiples of 100
- No maximum redemption limit
- Redemption processed instantly
- Check point balance anytime in app

## COLLECTIONS & OVERDUE
- Late payment fee: ₹500 for first default, ₹750 for subsequent
- Overlimit charges: 2.5% of overlimit amount (minimum ₹500)
- Card usage suspended if payment overdue by 30+ days
- Credit bureau reporting after 90 days of non-payment
- Payment plans available for financial hardship
- Waiver requests considered on case-by-case basis
- Settlement options available for chronic defaults

## FEES & CHARGES
- Joining Fee: ₹0 (Lifetime Free)
- Annual Fee: ₹0 (Lifetime Free)
- Foreign Currency Markup: 1% (lowest in India)
- Cash Advance Fee: 2.5% of amount (minimum ₹250)
- Overlimit Fee: 2.5% of overlimit amount (minimum ₹500)
- Late Payment Fee: ₹500-₹750 depending on outstanding
- Card Replacement Fee: ₹250
- Returned Payment Fee: ₹450

## CUSTOMER SUPPORT
- 24/7 customer support via app chat
- Phone support: 1800-XXX-XXXX (toll-free)
- Email support: support@getonecard.app
- Average response time: Under 2 minutes
- Dedicated relationship manager for premium customers
- Support available in English, Hindi, and 10+ regional languages
- Video KYC support available

## SECURITY & FRAUD PROTECTION
- Zero liability on fraudulent transactions
- Real-time fraud monitoring system
- Instant card lock/unlock via app
- Set custom transaction limits
- International usage toggle
- Virtual card for online security
- Contactless transaction limits
- Report lost/stolen card instantly via app
"""

# --- 5. RAG SYSTEM (Cached for Performance) ---
@st.cache_resource
def initialize_knowledge_base():
    """Initializes the Vector DB from comprehensive knowledge base."""
    try:
        text_splitter = CharacterTextSplitter(separator="\n", chunk_size=800, chunk_overlap=100)
        texts = text_splitter.split_text(ONECARD_KNOWLEDGE)
        
        embeddings = HuggingFaceEmbeddings(model_name="sentence-transformers/all-MiniLM-L6-v2")
        vector_db = FAISS.from_texts(texts, embeddings)
        return vector_db
    except Exception as e:
        st.error(f"Knowledge Base Error: {e}")
        return None

vector_db = initialize_knowledge_base()

# Initialize LLM
llm = ChatGoogleGenerativeAI(
    model="gemini-2.5-flash", # Use corrected model name
    google_api_key=GOOGLE_API_KEY,
    temperature=0.3,
    convert_system_message_to_human=True
)

# --- 6. AI-POWERED INTENT CLASSIFICATION ---
def classify_intent(user_query: str) -> dict:
    """
    Uses Gemini to intelligently classify user intent and extract parameters.
    """
    prompt = f"""You are an intent classifier for a credit card assistant. Analyze this query and respond with ONLY a JSON object.

Query: "{user_query}"

Classify into ONE of these intents:
- get_balance: Check outstanding balance, due date, or credit limit
- pay_bill: Make payment towards credit card bill
- block_card: Block/report lost or stolen card
- get_rewards: Check reward points balance
- redeem_rewards: Redeem reward points for cashback
- get_transactions: View recent transaction history
- convert_emi: Convert transaction to EMI
- enable_autopay: Enable automatic bill payment
- general_info: General questions about card features, policies, etc.

Extract any relevant parameters (amount, transaction_id, tenure, etc.)

Response format:
{{"intent": "intent_name", "params": {{}}, "confidence": 0.95}}

JSON only, no explanation:"""

    try:
        response = llm.invoke(prompt)
        # Clean response and parse JSON
        json_str = response.content.strip()
        json_str = json_str.replace("```json", "").replace("```", "").strip()
        return json.loads(json_str)
    except:
        return {"intent": "general_info", "params": {}, "confidence": 0.5}

# --- 7. ENHANCED LOGIC ROUTER ---
def process_query(user_query: str, debug_mode: bool = False) -> str:
    """
    Routes query using AI-powered intent classification.
    """
    # Classify intent using AI
    intent_data = classify_intent(user_query)
    intent = intent_data.get("intent", "general_info")
    params = intent_data.get("params", {})
    
    if debug_mode:
        st.sidebar.write(f"🧠 **Intent Detected**: {intent}")
        st.sidebar.write(f"📊 **Confidence**: {intent_data.get('confidence', 0):.0%}")
        st.sidebar.json(params)

    # Route to appropriate handler
    try:
        if intent == "get_balance":
            return api.get_balance()
            
        elif intent == "pay_bill":
            amount = params.get("amount") or extract_number(user_query)
            if amount:
                return api.pay_bill(float(amount))
            return "Please specify the payment amount. Example: 'Pay ₹5000'"
            
        elif intent == "block_card":
            reason = params.get("reason", "security concern")
            return api.block_card(reason)
            
        elif intent == "get_rewards":
            return api.get_reward_points()
            
        elif intent == "redeem_rewards":
            points = params.get("points") or extract_number(user_query)
            if points:
                return api.redeem_rewards(int(points))
            return "Please specify points to redeem. Example: 'Redeem 1000 points'"
            
        elif intent == "get_transactions":
            days = params.get("days", 30)
            return api.get_transactions(int(days))
            
        elif intent == "convert_emi":
            txn_id = params.get("transaction_id", 1)
            tenure = params.get("tenure", 3)
            return api.convert_to_emi(int(txn_id), int(tenure))
            
        elif intent == "enable_autopay":
            return api.enable_autopay()
            
        else: 
            if vector_db:
                retriever = vector_db.as_retriever(search_kwargs={"k": 3})
                qa_chain = RetrievalQA.from_chain_type(
                    llm=llm, 
                    chain_type="stuff", 
                    retriever=retriever,
                    return_source_documents=False
                )
                response = qa_chain.run(user_query)
                return response
            return "I can help you with balance, payments, rewards, and card information. What would you like to know?"
    
    except Exception as e:
        if debug_mode:
            return f"Error: {str(e)}"
        return "I encountered an issue processing your request. Please try rephrasing or contact support."

def extract_number(text: str) -> int:
    """Extract first number from text."""
    match = re.search(r'\d+', text.replace(',', ''))
    return int(match.group()) if match else None

# --- 8. TEXT-TO-SPEECH FUNCTION (Uses io.BytesIO) ---
def text_to_speech(text: str):
    """Convert text response to speech and returns the audio bytes."""
    try:
        # Clean text for speech (remove markdown, emojis)
        clean_text = re.sub(r'[*_#\-•]', '', text)
        clean_text = re.sub(r'[^\w\s,.!?₹]', '', clean_text)
        
        # Use an in-memory buffer (BytesIO)
        mp3_fp = io.BytesIO() 
        
        # Generate speech and save to the in-memory buffer
        tts = gTTS(text=clean_text, lang='en', slow=False)
        tts.write_to_fp(mp3_fp)
        mp3_fp.seek(0)
        
        # Return the bytes
        return mp3_fp.read() 
        
    except Exception as e:
        st.warning(f"Voice generation failed: {str(e)}")
        # Return None on failure
        return None

# --- 9. UI LAYOUT ---
# Sidebar
with st.sidebar:
    st.title("Credika Assistant")
    st.markdown("*Your AI-Powered Credit Companion*")
    st.markdown("---")
    
    # Voice Toggle
    st.header("🎙️ Voice Settings")
    voice_enabled = st.toggle("Enable Voice Responses", value=False, help="AI will speak responses")
    
    st.markdown("---")
    
    # Debug Mode
    st.header("🔧 Developer Controls")
    debug_mode = st.toggle("Show AI Logic Flow", value=False)
    
    st.markdown("---")
    
    # Quick Stats - Now updates dynamically
    st.header("📊 Quick Stats")
    
    # Initialize user_data if not exists
    if "user_data" not in st.session_state:
        # This will trigger MockBankAPI initialization
        temp_api = MockBankAPI()
    
    if "user_data" in st.session_state:
        data = st.session_state.user_data
        st.metric("Outstanding", f"₹{data['balance']:,.0f}", 
                  delta=None, delta_color="inverse")
        st.metric("Reward Points", f"{data['reward_points']:,}")
        st.metric("Available Credit", f"₹{data['limit'] - data['balance']:,.0f}")
    
    st.markdown("---")
    
    if st.button("🔄 Reset Conversation", use_container_width=True):
        st.session_state.messages = []
        if "user_data" in st.session_state:
            del st.session_state.user_data
        st.rerun()

# Main Chat Area
st.title("💬 Credika GenAI Assistant")

# Initialize chat history and audio state
if "messages" not in st.session_state:
    st.session_state.messages = [{
        "role": "assistant", 
        "content": "Welcome to OneCard! I'm Credika, your AI assistant.\n\nI can help you with:\n• 💳 Balance & Payments\n• 🎁 Reward Points\n• 📊 Transactions\n• 🔄 EMI Conversion\n• 📚 Card Policies\n\nHow can I assist you today?"
    }]

if "current_audio_bytes" not in st.session_state:
    st.session_state.current_audio_bytes = None


st.markdown("---")

# Display chat history
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# --- RENDER PERSISTENT AUDIO PLAYER (MOVED OUT OF LOOP) ---
if st.session_state.current_audio_bytes is not None:
    # The audio component is placed after the last message, which is the assistant's response.
    st.audio(st.session_state.current_audio_bytes, format="audio/mp3", autoplay=True)
    
    # IMPORTANT: Clear the bytes immediately so it only plays ONCE 
    st.session_state.current_audio_bytes = None 

# Chat Input
if prompt := st.chat_input("💬 Type your question or request..."):
    # Add user message
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        with st.spinner("Thinking..."):
            response = process_query(prompt, debug_mode)
            time.sleep(0.3)
            st.markdown(response)

            # Voice output if enabled
            if voice_enabled:
                with st.spinner("🎙️ Generating voice..."):
                    # 1. GENERATE AND STORE AUDIO BYTES
                    audio_data = text_to_speech(response)
                    if audio_data:
                        st.session_state.current_audio_bytes = audio_data 
    
    # Add assistant response to history
    st.session_state.messages.append({"role": "assistant", "content": response})
    
    # Force UI update to refresh Quick Stats AND PLAY AUDIO
    st.rerun()

# Footer
st.markdown("---")
st.caption("🔒 Secure • 🌐 Multi-Channel Ready • 🎯 AI-Powered | Credika © 2024")