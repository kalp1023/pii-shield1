"""Chatbot router for PII assistance - Brutalist AI Style."""
import random
from typing import List, Dict, Any, Optional
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.user import User
from app.routers.auth import get_current_active_user

router = APIRouter(prefix="/chatbot", tags=["chatbot"])


# ==================== Pydantic Models ====================

class ChatMessage(BaseModel):
    role: str
    content: str
    timestamp: Optional[str] = None


class ChatRequest(BaseModel):
    message: str
    history: List[ChatMessage] = []


class ChatResponse(BaseModel):
    response: str
    suggestions: List[str] = []
    related_topics: List[str] = []


# ==================== AI Knowledge Base ====================

KNOWLEDGE_BASE = {
    "greetings": [
        "SYSTEM ONLINE. PII SHIELD AI v2.0 READY.\n\nCOMMANDS AVAILABLE:\n> PII_TYPES\n> SANITIZE_MODES\n> FILE_SUPPORT\n> HELP",
        "INITIALIZED. AWAITING INPUT.\n\nQUERY EXAMPLES:\n- 'WHAT IS PII?'\n- 'MASK VS REDACT?'\n- 'SUPPORTED FILES?'",
        "AI ASSISTANT ACTIVE.\n\nHOW CAN I ASSIST WITH PII DETECTION?"
    ],
    
    "pii_types": {
        "email": "ENTITY: EMAIL\nPATTERN: user@domain.com\nMASK: use***@domain.com\nREDACT: [EMAIL]\nDETECTION: REGEX_PATTERN",
        
        "phone": "ENTITY: PHONE\nPATTERN: +91 98765 43210 / 9876543210\nMASK: +91 98*** ***10\nREDACT: [PHONE]\nDETECTION: REGEX_PATTERN",
        
        "aadhaar": "ENTITY: AADHAAR\nPATTERN: 1234 5678 9012 (12 DIGITS)\nMASK: 1234 **** ****\nREDACT: [AADHAAR]\nDETECTION: INDIAN_GOV_ID",
        
        "pan": "ENTITY: PAN CARD\nPATTERN: ABCDE1234F (10 ALPHANUMERIC)\nMASK: ABC****34F\nREDACT: [PAN]\nDETECTION: INDIAN_GOV_ID",
        
        "credit_card": "ENTITY: CREDIT CARD\nPATTERN: 13-19 DIGITS\nMASK: **** **** **** 1234\nREDACT: [CREDIT_CARD]\nDETECTION: LUHN_ALGORITHM",
        
        "ip_address": "ENTITY: IP ADDRESS\nPATTERN: IPv4 / IPv6\nMASK: 192.***.***.1\nREDACT: [IP_ADDRESS]\nDETECTION: NETWORK_PATTERN",
        
        "person_name": "ENTITY: PERSON NAME\nPATTERN: PROPER NOUNS\nMASK: J*** D**\nREDACT: [PERSON_NAME]\nDETECTION: NER_ML_MODEL",
        
        "address": "ENTITY: ADDRESS\nPATTERN: LOCATION DATA\nMASK: PARTIAL REDACTION\nREDACT: [ADDRESS]\nDETECTION: NER + PATTERNS",
        
        "bank_account": "ENTITY: BANK ACCOUNT\nPATTERN: 9-18 DIGITS\nMASK: **** **** 1234\nREDACT: [BANK_ACCOUNT]\nDETECTION: FINANCE_PATTERN",
        
        "ifsc": "ENTITY: IFSC CODE\nPATTERN: SBIN0001234 (11 CHARS)\nMASK: SBI******34\nREDACT: [IFSC]\nDETECTION: INDIAN_BANKING",
        
        "upi": "ENTITY: UPI ID\nPATTERN: user@upi\nMASK: us**@upi\nREDACT: [UPI]\nDETECTION: PAYMENT_PATTERN",
        
        "passport": "ENTITY: PASSPORT\nPATTERN: COUNTRY SPECIFIC\nMASK: PARTIAL\nREDACT: [PASSPORT]\nDETECTION: TRAVEL_DOCUMENT",
        
        "dob": "ENTITY: DATE OF BIRTH\nPATTERN: DD/MM/YYYY\nMASK: **/**/****\nREDACT: [DOB]\nDETECTION: DATE_PATTERN"
    },
    
    "sanitization_modes": {
        "mask": """MODE: MASK
FUNCTION: PARTIAL REDACTION
USE CASE: PARTIAL VISIBILITY NEEDED

EXAMPLE:
INPUT:  john.doe@email.com
OUTPUT: jo***.***@email.com

ALGORITHM: CHARACTER_REPLACEMENT
RETENTION: FIRST/last 2-3 CHARS""",
        
        "redact": """MODE: REDACT
FUNCTION: FULL REPLACEMENT
USE CASE: MAXIMUM PRIVACY

EXAMPLE:
INPUT:  john.doe@email.com
OUTPUT: [EMAIL]

ALGORITHM: ENTITY_TAGGING
RETENTION: NONE""",
        
        "tokenize": """MODE: TOKENIZE
FUNCTION: STABLE TOKEN REPLACEMENT
USE CASE: ANALYTICS + PRIVACY

EXAMPLE:
INPUT:  john.doe@email.com
OUTPUT: <TOKEN_1234>

ALGORITHM: HASH_MAPPING
RETENTION: CONSISTENT MAPPING"""
    },
    
    "file_types": {
        "sql": """FILE TYPE: SQL
EXTENSION: .sql
PROCESSING: PARSE INSERT STATEMENTS
PII_LOCATION: VALUES CLAUSE
OUTPUT: SANITIZED SQL FILE""",
        
        "pdf": """FILE TYPE: PDF
EXTENSION: .pdf
PROCESSING: PAGE-BY-PAGE EXTRACTION
PII_LOCATION: TEXT CONTENT
OUTPUT: SANITIZED PDF""",
        
        "docx": """FILE TYPE: WORD
EXTENSION: .docx
PROCESSING: PARAGRAPH EXTRACTION
PII_LOCATION: DOCUMENT TEXT
OUTPUT: SANITIZED DOCX""",
        
        "txt": """FILE TYPE: TEXT
EXTENSION: .txt
PROCESSING: LINE-BY-LINE
PII_LOCATION: ANY TEXT
OUTPUT: SANITIZED TXT""",
        
        "csv": """FILE TYPE: CSV
EXTENSION: .csv
PROCESSING: CELL-BY-CELL
PII_LOCATION: DATA CELLS
OUTPUT: SANITIZED CSV"""
    },
    
    "help_topics": {
        "getting_started": """QUICK START GUIDE:

1. LOGIN WITH CREDENTIALS
2. NAVIGATE TO ANALYZER
3. INPUT TEXT FOR SCANNING
4. SELECT SANITIZATION MODE
5. EXECUTE ANALYSIS

FOR FILES: USE UPLOAD MODULE
(ADMIN ACCESS REQUIRED)""",
        
        "dashboard": """DASHBOARD MODULE:

ADMIN: FULL STATISTICS VIEW
- USER COUNT
- FILE PROCESSING STATS
- ENTITY DETECTION METRICS
- ACTIVITY CHARTS

USER: BASIC NAVIGATION ONLY""",
        
        "text_analyzer": """ANALYZER MODULE:

SINGLE MODE:
- ONE TEXT INPUT
- SELECTED SANITIZATION
- ENTITY BREAKDOWN

COMPARE MODE:
- ALL MODES SIDE-BY-SIDE

BATCH MODE:
- MULTIPLE TEXTS
- AGGREGATE RESULTS""",
        
        "files": """FILES MODULE:

FUNCTIONS:
- BROWSE PROCESSED FILES
- DOWNLOAD SANITIZED VERSIONS
- PREVIEW CONTENT
- VIEW ENTITY COUNTS

ADMIN ONLY:
- DOWNLOAD ORIGINALS""",
        
        "upload": """UPLOAD MODULE (ADMIN):

SUPPORTED FORMATS:
- SQL, PDF, DOCX
- CSV, JSON, TXT

PROCESS:
1. SELECT FILE
2. CHOOSE MODE
3. UPLOAD & PROCESS
4. VIEW RESULTS""",
        
        "analytics": """ANALYTICS MODULE:

TRENDS: TIME-SERIES DATA
ACTIVITY: USER ACTION LOGS
STATS: SYSTEM METRICS

FILTERS:
- DATE RANGE
- EVENT TYPE
- USERNAME""",
        
        "users": """USER MANAGEMENT:

ADMIN CAPABILITIES:
- CREATE NEW USERS
- VIEW USER DETAILS
- DEACTIVATE ACCOUNTS

ROLES:
- ADMIN: FULL ACCESS
- STANDARD: LIMITED ACCESS""",
        
        "audit": """AUDIT LOGS:

RECORDED EVENTS:
- FILE UPLOADS/DOWNLOADS
- USER LOGINS
- PII DETECTION EVENTS
- SYSTEM ACTIONS

FILTERS AVAILABLE"""
    }
}


# ==================== Intent Detection ====================

def detect_intent(message: str) -> tuple:
    """Detect user intent from message."""
    msg = message.upper().strip()
    
    # Greetings
    if any(x in msg for x in ["HELLO", "HI", "HEY", "GREETINGS"]):
        return "greeting", None
    
    # PII types
    pii_keywords = {
        "EMAIL": ["EMAIL", "E-MAIL", "MAIL"],
        "PHONE": ["PHONE", "MOBILE", "TELEPHONE", "CONTACT"],
        "AADHAAR": ["AADHAAR", "AADHAR", "UID"],
        "PAN": ["PAN", "PERMANENT ACCOUNT"],
        "CREDIT_CARD": ["CREDIT CARD", "DEBIT CARD", "CARD NUMBER"],
        "IP_ADDRESS": ["IP ADDRESS", "IP "],
        "PERSON_NAME": ["NAME", "PERSON NAME"],
        "ADDRESS": ["ADDRESS", "LOCATION"],
        "BANK_ACCOUNT": ["BANK ACCOUNT", "ACCOUNT NUMBER"],
        "IFSC": ["IFSC"],
        "UPI": ["UPI"],
        "PASSPORT": ["PASSPORT"],
        "DOB": ["DOB", "DATE OF BIRTH", "BIRTH DATE"]
    }
    
    for pii_type, keywords in pii_keywords.items():
        if any(kw in msg for kw in keywords):
            return "pii_info", pii_type
    
    # All PII types
    if any(x in msg for x in ["ALL PII", "PII TYPES", "WHAT PII", "DETECT WHAT"]):
        return "all_pii", None
    
    # Sanitization modes
    mode_keywords = {
        "mask": ["MASK", "MASKING"],
        "redact": ["REDACT", "REDACTION", "REMOVE"],
        "tokenize": ["TOKEN", "TOKENIZE"]
    }
    
    for mode, keywords in mode_keywords.items():
        if any(kw in msg for kw in keywords):
            return "mode_info", mode
    
    # Compare modes
    if any(x in msg for x in ["COMPARE", "VS", "VERSUS", "DIFFERENCE"]):
        return "compare_modes", None
    
    # File types
    file_keywords = {
        "sql": ["SQL", "DATABASE"],
        "pdf": ["PDF"],
        "docx": ["DOCX", "WORD"],
        "txt": ["TXT", "TEXT FILE"],
        "csv": ["CSV"]
    }
    
    for file_type, keywords in file_keywords.items():
        if any(kw in msg for kw in keywords):
            return "file_info", file_type
    
    # All file types
    if any(x in msg for x in ["ALL FILES", "FILE TYPES", "SUPPORTED FILES", "FILE SUPPORT"]):
        return "all_files", None
    
    # Help topics
    help_keywords = {
        "getting_started": ["GET STARTED", "BEGIN", "START", "HOW TO USE"],
        "dashboard": ["DASHBOARD"],
        "text_analyzer": ["ANALYZER", "ANALYZE TEXT"],
        "files": ["FILES MODULE", "FILE MODULE"],
        "upload": ["UPLOAD", "PROCESS FILE"],
        "analytics": ["ANALYTICS", "TRENDS"],
        "users": ["USERS", "USER MANAGEMENT"],
        "audit": ["AUDIT", "LOGS"]
    }
    
    for topic, keywords in help_keywords.items():
        if any(kw in msg for kw in keywords):
            return "help", topic
    
    # PII Definition
    if any(x in msg for x in ["WHAT IS PII", "PII MEANING", "DEFINE PII", "PERSONAL INFORMATION"]):
        return "pii_definition", None
    
    # How it works
    if any(x in msg for x in ["HOW DOES", "HOW IT WORKS", "WORKING", "PROCESS"]):
        return "how_it_works", None
    
    # Examples
    if any(x in msg for x in ["EXAMPLE", "SAMPLE", "DEMO"]):
        return "examples", None
    
    # Thanks
    if any(x in msg for x in ["THANK", "THANKS"]):
        return "thanks", None
    
    # Goodbye
    if any(x in msg for x in ["BYE", "GOODBYE", "EXIT"]):
        return "goodbye", None
    
    return "unknown", None


def generate_response(intent: str, entity: str, history: List[ChatMessage]) -> Dict[str, Any]:
    """Generate AI-style response."""
    
    if intent == "greeting":
        return {
            "response": random.choice(KNOWLEDGE_BASE["greetings"]),
            "suggestions": ["PII TYPES", "SANITIZE MODES", "FILE SUPPORT"],
            "related_topics": ["GETTING STARTED", "HELP"]
        }
    
    elif intent == "pii_info" and entity:
        info = KNOWLEDGE_BASE["pii_types"].get(entity, "DATA NOT FOUND")
        return {
            "response": info,
            "suggestions": ["ALL PII TYPES", "MASK MODE", "HOW TO DETECT"],
            "related_topics": ["SANITIZATION", "FILE PROCESSING"]
        }
    
    elif intent == "all_pii":
        pii_list = "\n\n".join([f"► {k.upper().replace('_', ' ')}" for k in KNOWLEDGE_BASE["pii_types"].keys()])
        return {
            "response": f"DETECTABLE ENTITIES:\n\n{pii_list}\n\nQUERY SPECIFIC TYPE FOR DETAILS.",
            "suggestions": ["EMAIL", "PHONE", "AADHAAR"],
            "related_topics": ["SANITIZATION MODES", "DETECTION ACCURACY"]
        }
    
    elif intent == "mode_info" and entity:
        info = KNOWLEDGE_BASE["sanitization_modes"].get(entity, "DATA NOT FOUND")
        return {
            "response": info,
            "suggestions": ["COMPARE MODES", "WHEN TO USE MASK", "TOKENIZE EXAMPLE"],
            "related_topics": ["PII TYPES", "FILE UPLOAD"]
        }
    
    elif intent == "compare_modes":
        return {
            "response": """MODE COMPARISON:

MASK:
- PARTIAL VISIBILITY
- USABLE FOR REFERENCE

REDACT:
- MAXIMUM SECURITY
- NO DATA EXPOSURE

TOKENIZE:
- ANALYTICS READY
- CONSISTENT MAPPING

USE ANALYZER > COMPARE FOR LIVE DEMO.""",
            "suggestions": ["MASK DETAILS", "REDACT DETAILS", "TOKENIZE DETAILS"],
            "related_topics": ["PII TYPES", "ANALYZER"]
        }
    
    elif intent == "file_info" and entity:
        info = KNOWLEDGE_BASE["file_types"].get(entity, "DATA NOT FOUND")
        return {
            "response": info,
            "suggestions": ["ALL FILE TYPES", "UPLOAD PROCESS", "SUPPORTED FORMATS"],
            "related_topics": ["UPLOAD", "ANALYZER"]
        }
    
    elif intent == "all_files":
        file_list = "\n\n".join([f"► {k.upper()}" for k in KNOWLEDGE_BASE["file_types"].keys()])
        return {
            "response": f"SUPPORTED FORMATS:\n\n{file_list}\n\nQUERY SPECIFIC TYPE FOR DETAILS.",
            "suggestions": ["SQL FILES", "PDF FILES", "UPLOAD HELP"],
            "related_topics": ["UPLOAD MODULE", "ANALYZER"]
        }
    
    elif intent == "help" and entity:
        info = KNOWLEDGE_BASE["help_topics"].get(entity, "DATA NOT FOUND")
        return {
            "response": info,
            "suggestions": ["NEXT STEPS", "RELATED MODULES"],
            "related_topics": ["ANALYZER", "FILES"]
        }
    
    elif intent == "pii_definition":
        return {
            "response": """DEFINITION: PII

PERSONALLY IDENTIFIABLE INFORMATION
ANY DATA THAT CAN IDENTIFY AN INDIVIDUAL.

CATEGORIES:
► CONTACT (EMAIL, PHONE)
► IDENTITY (NAME, DOB)
► GOVERNMENT (AADHAAR, PAN, PASSPORT)
► FINANCIAL (CARDS, ACCOUNTS)
► BIOMETRIC (FINGERPRINT, FACE)

PROTECTION REQUIRED BY LAW.""",
            "suggestions": ["PII TYPES", "DETECTION METHODS", "COMPLIANCE"],
            "related_topics": ["SANITIZATION", "SECURITY"]
        }
    
    elif intent == "how_it_works":
        return {
            "response": """DETECTION PIPELINE:

STAGE 1: PATTERN MATCHING
- REGEX FOR STRUCTURED DATA
- EMAIL, PHONE, IDs

STAGE 2: NER MODEL
- MACHINE LEARNING
- NAMES, LOCATIONS

STAGE 3: CUSTOM RULES
- DOMAIN-SPECIFIC
- AADHAAR, PAN VALIDATION

STAGE 4: SANITIZATION
- APPLY SELECTED MODE
- OUTPUT CLEAN DATA""",
            "suggestions": ["DETECTION ACCURACY", "SUPPORTED ENTITIES", "SANITIZATION"],
            "related_topics": ["PII TYPES", "FILE PROCESSING"]
        }
    
    elif intent == "examples":
        return {
            "response": """DETECTION EXAMPLES:

EMAIL:
INPUT:  john.doe@company.com
MASK:   jo***.***@company.com
REDACT: [EMAIL]

PHONE:
INPUT:  +91 98765 43210
MASK:   +91 98*** ***10
REDACT: [PHONE]

AADHAAR:
INPUT:  1234 5678 9012
MASK:   1234 **** ****
REDACT: [AADHAAR]

USE ANALYZER FOR LIVE TESTING.""",
            "suggestions": ["MORE EXAMPLES", "TEST IN ANALYZER", "ALL ENTITIES"],
            "related_topics": ["ANALYZER", "SANITIZATION MODES"]
        }
    
    elif intent == "thanks":
        return {
            "response": "ACKNOWLEDGED. SYSTEM READY FOR NEXT QUERY.",
            "suggestions": ["HELP", "ANALYZER", "FILE UPLOAD"],
            "related_topics": []
        }
    
    elif intent == "goodbye":
        return {
            "response": "SESSION TERMINATED. SECURE YOUR DATA.",
            "suggestions": [],
            "related_topics": []
        }
    
    else:
        return {
            "response": """COMMAND NOT RECOGNIZED.

AVAILABLE QUERIES:
► PII TYPES
► SANITIZATION MODES
► FILE SUPPORT
► SYSTEM HELP
► EXAMPLES

PLEASE RESTATE YOUR QUERY.""",
            "suggestions": ["WHAT IS PII?", "HOW TO USE", "FILE TYPES"],
            "related_topics": ["HELP", "GETTING STARTED"]
        }


# ==================== Endpoints ====================

@router.post("/chat", response_model=ChatResponse)
async def chat(
    request: ChatRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Process chat message and return AI response."""
    intent, entity = detect_intent(request.message)
    result = generate_response(intent, entity, request.history)
    
    return ChatResponse(
        response=result["response"],
        suggestions=result["suggestions"],
        related_topics=result["related_topics"]
    )


@router.get("/quick-actions")
async def get_quick_actions(
    current_user: User = Depends(get_current_active_user)
):
    """Get quick action commands."""
    return {
        "actions": [
            {"id": "pii_types", "label": "PII TYPES", "command": "LIST ALL PII TYPES"},
            {"id": "sanitize", "label": "SANITIZE", "command": "EXPLAIN SANITIZATION MODES"},
            {"id": "files", "label": "FILES", "command": "LIST SUPPORTED FILE TYPES"},
            {"id": "help", "label": "HELP", "command": "GETTING STARTED"}
        ]
    }


@router.get("/examples")
async def get_examples(
    current_user: User = Depends(get_current_active_user)
):
    """Get example detection cases."""
    return {
        "examples": [
            {
                "entity": "EMAIL",
                "original": "john.doe@company.com",
                "mask": "jo***.***@company.com",
                "redact": "[EMAIL]",
                "tokenize": "<TOKEN_1234>"
            },
            {
                "entity": "PHONE",
                "original": "+91 98765 43210",
                "mask": "+91 98*** ***10",
                "redact": "[PHONE]",
                "tokenize": "<TOKEN_5678>"
            },
            {
                "entity": "AADHAAR",
                "original": "1234 5678 9012",
                "mask": "1234 **** ****",
                "redact": "[AADHAAR]",
                "tokenize": "<TOKEN_9012>"
            }
        ]
    }
