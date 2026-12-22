"""Six job listings taken from four advertisements supplied to GCB.

Wording is professional and faithful to the advertisements. Anything an advertisement did not state is
written as "to be confirmed" or left blank, never guessed. All six are outside India, so none can be
published until GCB enters its MEA Recruiting Agent registration number in Site settings.
"""

WHATSAPP = "https://chat.whatsapp.com/FYB9rg6L4mb34NFLfg4Kj1"
CONTACT = ("Join our WhatsApp group to apply: " + WHATSAPP + ". Our team will ask for your resume and documents. "
           "Share them only in a private chat with our team, never in the group. Never pay anyone for a job offer.")
STEEL = "Steel manufacturing company (name to be confirmed)"
TO_CONFIRM = "To be confirmed"
NOT_STATED = "Pay was not stated in the advertisement. Ask us before you apply."

LISTINGS = [
    {
        "title": "Junior Accountant",
        "employer_name": STEEL,
        "industry": "finance",
        "city": TO_CONFIRM,
        "country": "Angola",
        "job_type": "full_time",
        "work_mode": "onsite",
        "experience_level": "mid",
        "experience_requirement": "Minimum 3 to 4 years",
        "intro": "A leading steel manufacturing company in Central Africa is recruiting a Junior Accountant "
                 "for its Angola operations. Benefits as advertised: free food, accommodation and transportation.",
        "responsibilities": [
            "Make day-to-day accounting entries",
            "Prepare and maintain ledgers and accounting records",
            "Assist with monthly financial statements and vendor and customer reconciliations",
            "Monitor outstanding payments and receivables",
            "File invoices, receipts and supporting documents properly",
            "Assist with VAT calculations, VAT returns and related documents",
            "Support month-end and year-end closing",
            "Ensure accuracy and completeness of financial records",
        ],
        "requirements": [
            "B.Com, M.Com or an equivalent qualification",
            "Minimum 3 to 4 years of accounting experience",
        ],
        "salary": None,
        "how_to_apply": CONTACT,
        "poster_facts": [("Qualification", "B.Com, M.Com or equivalent"), ("Experience", "Minimum 3 to 4 years")],
    },
    {
        "title": "Accountant",
        "employer_name": STEEL,
        "industry": "finance",
        "city": TO_CONFIRM,
        "country": "Democratic Republic of the Congo",
        "job_type": "full_time",
        "work_mode": "onsite",
        "experience_level": "mid",
        "experience_requirement": "Minimum 5 to 6 years in financial accounting",
        "intro": "A leading steel manufacturing company is recruiting an Accountant for its operations in the "
                 "Democratic Republic of the Congo. Benefits as advertised: free food, accommodation and transportation.",
        "responsibilities": [
            "Prepare and finalise financial statements",
            "Keep the double-entry accounting system",
            "Prepare the annual budget for government accounts",
            "Handle accounts payable and accounts receivable invoicing",
            "Record raw material purchases and reconcile them",
            "Reconcile debtors and creditors",
            "Reconcile TVA payable and receivable",
            "Post import and local payments",
            "Handle banking work for outward and inward remittances",
            "Keep proper documentation and records at the end of each month",
        ],
        "requirements": [
            "CMA qualified",
            "Minimum 5 to 6 years of relevant experience in financial accounting",
            "Strong experience finalising accounts and MIS for government accounting",
            "Tally ERP 9 and Tally Prime",
            "MS Excel, MS Word, Microsoft Teams and Outlook",
        ],
        "salary": None,
        "how_to_apply": CONTACT,
        "poster_facts": [("Qualification", "CMA qualified"), ("Experience", "Minimum 5 to 6 years")],
    },
    {
        "title": "Customer Care Associate, Logistics and Delivery",
        "employer_name": "Client of Global Career Bureau (name to be confirmed)",
        "industry": "customer_service",
        "city": "Dubai",
        "country": "United Arab Emirates",
        "job_type": "full_time",
        "work_mode": "onsite",
        "experience_level": "entry",
        "experience_requirement": "Customer service, telecalling or call centre experience",
        "intro": "Our client in Dubai is hiring Customer Care Associates for its logistics and delivery operations.",
        "responsibilities": [
            "Handle inbound and outbound calls",
            "Confirm delivery details and schedules",
            "Follow up on delayed deliveries",
            "Coordinate with drivers and delivery teams",
            "Resolve customer enquiries and complaints",
        ],
        "requirements": [
            "Customer service, telecalling or call centre experience",
            "UAE experience preferred",
            "Logistics, courier or last-mile delivery experience highly preferred",
            "Good spoken English",
            "Basic computer and CRM skills",
        ],
        "salary": None,
        "how_to_apply": CONTACT,
        "poster_facts": [("Experience", "Call centre or customer service"), ("Employment", "Full-time")],
    },
    {
        "title": "Tea Attendant",
        "employer_name": "Ms. Diplomatic (employer to be confirmed)",
        "industry": "hospitality",
        "city": TO_CONFIRM,
        "country": "Qatar",
        "job_type": "full_time",
        "work_mode": "onsite",
        "experience_level": "entry",
        "experience_requirement": "Not stated in the advertisement",
        "intro": "Ms. Diplomatic is advertising tea attendant roles in Qatar.",
        "responsibilities": [],
        "requirements": ["Good spoken English"],
        "salary": "Salary as advertised: 1,000 plus 300 food allowance (currency and pay period to be confirmed).",
        "how_to_apply": "Have these ready one day before the interview: CV, educational certificate, experience "
                        "certificate and a full-size photo. " + CONTACT,
        "poster_facts": [("Hours", "8 hours a day, 6 days a week"), ("Pay", "1,000 + 300 food allowance")],
    },
    {
        "title": "Waiter",
        "employer_name": "Ms. Diplomatic (employer to be confirmed)",
        "industry": "hospitality",
        "city": TO_CONFIRM,
        "country": "Qatar",
        "job_type": "full_time",
        "work_mode": "onsite",
        "experience_level": "entry",
        "experience_requirement": "Not stated in the advertisement",
        "intro": "Ms. Diplomatic is advertising waiter roles in Qatar.",
        "responsibilities": [],
        "requirements": ["Good spoken English"],
        "salary": "Salary as advertised: 1,200 plus 300 food allowance (currency and pay period to be confirmed).",
        "how_to_apply": "Have these ready one day before the interview: CV, educational certificate, experience "
                        "certificate and a full-size photo. " + CONTACT,
        "poster_facts": [("Hours", "8 hours a day, 6 days a week"), ("Pay", "1,200 + 300 food allowance")],
    },
    {
        "title": "HSE Officer",
        "employer_name": "Employer name to be confirmed",
        "industry": "safety",
        "city": "Abu Dhabi",
        "country": "United Arab Emirates",
        "job_type": "full_time",
        "work_mode": "onsite",
        "experience_level": "senior",
        "experience_requirement": "5 to 8 years, including ADNOC experience",
        "intro": "An urgent requirement for an HSE Officer on an oil and gas project in Abu Dhabi, UAE. "
                 "The project covers both onshore and offshore work. Immediate joiners are welcome.",
        "responsibilities": [],
        "requirements": [
            "5 to 8 years of HSE experience",
            "Experience on both onshore and offshore projects",
            "ADNOC experience (mandatory)",
            "ISO certification (preferred)",
            "Open to any nationality",
            "Currently available locally in the UAE",
        ],
        "salary_min": 6500,
        "salary_max": 9000,
        "salary_currency": "AED",
        "salary_period": "month",
        "how_to_apply": CONTACT,
        "poster_facts": [("Experience", "5 to 8 years, ADNOC mandatory"), ("Pay", "AED 6,500 to 9,000 a month")],
    },
]


def description_for(listing):
    """The public description: the intro, the duties, then anything that was not stated."""
    parts = [listing["intro"]]
    if listing["responsibilities"]:
        parts.append("Key responsibilities:\n" + "\n".join(listing["responsibilities"]))
    if listing.get("salary"):
        parts.append(listing["salary"])
    elif not listing.get("salary_min"):
        parts.append(NOT_STATED)
    return "\n\n".join(parts)
