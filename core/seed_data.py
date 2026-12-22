"""Starting copy. All of it is editable in the admin. It makes no claims about awards, partners or results."""

SERVICES = [
    {
        "key": "recruitment",
        "title": "Recruitment and Job Placement",
        "summary": "Search openings, apply with your resume and get support on the way to an offer.",
        "body": "Finding the right role takes more than sending the same resume everywhere. We help candidates "
                "present their experience clearly, apply for roles that fit and follow each application.\n\n"
                "No one can honestly guarantee you a job. What we can offer is a structured process, clear "
                "communication and your permission before your details are shared with any employer.",
        "items": "Job opportunities\nCandidate sourcing\nRecruitment assistance\nEmployer connections\n"
                 "Professional placement support",
    },
    {
        "key": "education",
        "title": "Education Consultancy",
        "summary": "Choose courses and institutions with a clear view of where they can lead.",
        "body": "A good course choice starts with the person, not the brochure. We look at your marks, budget, "
                "interests and long-term plans, then help you shortlist courses and institutions.\n\n"
                "Admission, scholarship and visa decisions are made by institutions and governments. We cannot "
                "guarantee any of them.",
        "items": "Academic counselling\nCourse discovery\nUniversity selection\nAdmission guidance\n"
                 "Study destination guidance\nApplication assistance\nScholarship information",
    },
    {
        "key": "counselling",
        "title": "Career Counselling",
        "summary": "One-to-one guidance for students, professionals and people changing direction.",
        "body": "Counselling gives you time to think properly about your next step with someone who asks useful "
                "questions.\n\nSessions are career guidance. They are not psychological therapy or medical care.",
        "items": "Career assessments\nCareer planning\nProfessional direction\nCareer transitions\n"
                 "Personalised counselling",
    },
    {
        "key": "corporate",
        "title": "Corporate Recruitment",
        "summary": "Hiring support for organisations, from sourcing to screening.",
        "body": "Tell us the role, the skills that matter and your timeline. We agree the scope and terms in "
                "writing before any recruitment work starts.",
        "items": "Talent acquisition\nWorkforce recruitment\nEmployer recruitment support\nCandidate screening\n"
                 "Recruitment partnerships",
    },
    {
        "key": "international",
        "title": "International Opportunities",
        "summary": "Guidance on overseas study and careers, grounded in official sources.",
        "body": "Studying or working abroad involves rules that change often. We help you compare options and "
                "point you to the official source for each requirement.\n\nWe are not immigration lawyers. For "
                "visa advice, use the official government website or a suitably authorised adviser.",
        "items": "Overseas career guidance\nInternational education guidance\nGlobal professional opportunities\n"
                 "Cross-border institutional partnerships",
    },
    {
        "key": "development",
        "title": "Professional Development",
        "summary": "Build the skills and confidence that the next role asks for.",
        "body": "Small, specific improvements add up: a sharper resume, a rehearsed interview answer, a skill you "
                "can demonstrate. We help you choose what to work on first.",
        "items": "Skill development\nProfessional training\nInterview preparation\nCV and resume assistance\n"
                 "Workplace readiness",
    },
]

DESTINATIONS = [
    {
        "slug": "united-kingdom", "name": "United Kingdom",
        "summary": "Universities across England, Scotland, Wales and Northern Ireland.",
        "overview": "The UK offers undergraduate, postgraduate and research study. International students "
                    "usually need a Student visa, which depends on an offer from a licensed student sponsor.",
        "considerations": "Confirm the institution is a licensed student sponsor\nBudget for tuition, living "
                          "costs and visa charges\nCheck current rules on work during and after study\nNote each "
                          "course's own application deadline",
        "official_label": "UK government: Student visa", "official_url": "https://www.gov.uk/student-visa",
    },
    {
        "slug": "united-states", "name": "United States",
        "summary": "A wide range of institutions, from community colleges to research universities.",
        "overview": "US higher education is broad and flexible. Accreditation is carried out by independent "
                    "bodies, so check it for every institution you consider.",
        "considerations": "Verify accreditation\nCheck which entrance and English tests each programme asks "
                          "for\nCompare the full cost of attendance with any aid offered\nAllow time for the "
                          "visa interview",
        "official_label": "EducationUSA", "official_url": "https://educationusa.state.gov/",
    },
    {
        "slug": "canada", "name": "Canada",
        "summary": "Colleges and universities across provinces, each with its own requirements.",
        "overview": "Most international students need a study permit before travelling. Some applicants also "
                    "need an attestation letter from the province.",
        "considerations": "Check the current study permit requirements\nConfirm whether a provincial attestation "
                          "letter applies to you\nReview rules on work during and after study\nCompare living "
                          "costs between cities",
        "official_label": "Government of Canada: Study in Canada",
        "official_url": "https://www.canada.ca/study-in-canada",
    },
    {
        "slug": "australia", "name": "Australia",
        "summary": "Universities and vocational education providers with international intakes.",
        "overview": "Australia offers higher education, vocational training and English language courses. The "
                    "government's Study Australia website is a reliable place to start.",
        "considerations": "Check the provider and course are approved for international students\nReview "
                          "current student visa conditions\nBudget for health cover and living costs\nPlan "
                          "around the intake dates",
        "official_label": "Study Australia", "official_url": "https://www.studyaustralia.gov.au/",
    },
    {
        "slug": "germany", "name": "Germany",
        "summary": "Research universities, universities of applied sciences and specialist colleges.",
        "overview": "Germany has several kinds of higher education institution. Many applicants must arrange a "
                    "student visa through a German mission before travelling.",
        "considerations": "Check the language of instruction\nConfirm your school or degree qualification is "
                          "accepted\nUnderstand the proof of funds requirement\nLook at DAAD information on "
                          "programmes and scholarships",
        "official_label": "DAAD (German Academic Exchange Service)", "official_url": "https://www.daad.de/en/",
    },
    {
        "slug": "ireland", "name": "Ireland",
        "summary": "English-language study with universities and institutes of technology.",
        "overview": "Students from outside the EEA and Switzerland should check that their programme is on "
                    "Ireland's list of eligible programmes and whether they need a visa.",
        "considerations": "Check the programme is on the eligible list\nConfirm visa and registration "
                          "requirements\nBudget for accommodation early\nReview work permissions for students",
        "official_label": "Irish Immigration: Coming to study",
        "official_url": "https://www.irishimmigration.ie/coming-to-study/",
    },
    {
        "slug": "india", "name": "India",
        "summary": "Central, state, deemed and private universities, plus professional institutes.",
        "overview": "India offers a very wide choice of courses. Always confirm that the university is "
                    "recognised and that professional courses have the relevant approval.",
        "considerations": "Check recognition with the University Grants Commission\nConfirm professional "
                          "council approval where it applies\nAsk for the full fee structure and refund rules\n"
                          "Track entrance examination dates",
        "official_label": "University Grants Commission", "official_url": "https://www.ugc.gov.in/",
    },
    {
        "slug": "other-destinations", "name": "Other destinations",
        "summary": "Considering somewhere else? Ask us what we can and cannot help with.",
        "overview": "If your preferred country is not listed, send an education enquiry. We will tell you "
                    "plainly whether we can support it.",
        "considerations": "Use the country's official education and immigration websites\nVerify that the "
                          "institution is recognised\nConfirm the qualification will be accepted where you plan "
                          "to work",
        "official_label": "", "official_url": "",
    },
]

CATEGORIES = [
    ("career-advice", "Career advice"), ("employment-trends", "Employment trends"),
    ("education-updates", "Education updates"), ("interview-guidance", "Interview guidance"),
    ("resume-advice", "Resume advice"), ("professional-development", "Professional development"),
    ("international-education", "International education"),
]

ARTICLES = [
    {
        "slug": "resume-that-gets-read", "category": "resume-advice",
        "title": "Writing a resume that gets read",
        "summary": "Lead with evidence, keep it short and tailor it to the role in front of you.",
        "body": "A recruiter often decides what to read next within moments. Make the first third of the page "
                "carry your strongest, most relevant evidence.\n\n## Start with a short profile\nTwo or three "
                "lines that say what you do, what you have done and what you want next.\n\n## Show results, not "
                "duties\n- Replace 'responsible for reports' with what the reports changed.\n- Use numbers only "
                "where you can explain them in an interview.\n- Put the most relevant item first in each list.\n\n"
                "## Keep the format plain\nOne column, standard headings and a readable font. Save as PDF unless "
                "the employer asks for Word.\n\n## Before you send\nRead the vacancy again. If it asks for "
                "something you have, make sure a reader can find it in seconds.",
    },
    {
        "slug": "one-week-interview-plan", "category": "interview-guidance",
        "title": "A one-week interview preparation plan",
        "summary": "Spread the work over a week so the day itself feels familiar.",
        "body": "## Days one and two: understand the role\nList what the job asks for and match each point to "
                "something you have done.\n\n## Days three and four: prepare stories\nFor each important skill, "
                "outline a situation, what you did and what happened.\n\n## Day five: practise aloud\nRecord "
                "yourself or ask a friend to question you. Shorten anything that wanders.\n\n## Day six: prepare "
                "questions\n- What would success look like in the first six months?\n- How is the team "
                "organised?\n- What happens after this interview?\n\n## Day seven: logistics\nCheck the time, "
                "route or video link, documents and clothing. Then rest.",
    },
    {
        "slug": "choosing-a-course", "category": "career-advice",
        "title": "Choosing a course when you are not sure yet",
        "summary": "You do not need a lifelong plan. You need a sensible next step that keeps options open.",
        "body": "Uncertainty is normal. The aim is to reduce it enough to make a good decision.\n\n## Look at "
                "what you already do well\nSubjects, projects and tasks you return to without being asked are "
                "useful clues.\n\n## Read job descriptions\nFind five roles that interest you and note what they "
                "ask for. Courses make more sense when you can see where they lead.\n\n## Test before you commit\n"
                "- Try a short introductory module.\n- Talk to someone doing the work.\n- Spend a day building "
                "or writing something in the field.\n\n## Check the practical limits\nCost, location, entry "
                "requirements and time matter as much as interest.",
    },
    {
        "slug": "spot-a-fake-job-offer", "category": "career-advice",
        "title": "How to spot a fake job offer",
        "summary": "Warning signs to check before you share documents or send money.",
        "body": "Fraudulent offers often look urgent and generous.\n\n## Warning signs\n- You are asked to pay "
                "to receive an offer or to 'reserve' a position.\n- The sender uses a free email address while "
                "claiming to be a large company.\n- There was no real interview.\n- You are pushed to decide "
                "today.\n\n## Verify independently\nFind the employer's official website yourself and contact "
                "them through it.\n\n## Working abroad from India\nRecruiting agents for overseas jobs must be "
                "registered with the Ministry of External Affairs. Check the agent on the government's eMigrate "
                "portal (emigrate.gov.in) before you pay or hand over your passport.",
    },
    {
        "slug": "changing-careers", "category": "professional-development",
        "title": "Changing careers without starting from zero",
        "summary": "Much of what you know travels with you. Name it, then fill the gaps.",
        "body": "## Take stock\nList the skills you use each week: organising, explaining, analysing, selling, "
                "building. Many apply in more than one field.\n\n## Compare with the new role\nMark what you "
                "already have, what you partly have and what is missing.\n\n## Close one gap at a time\nA small "
                "finished project shows more than a long list of unfinished courses.\n\n## Protect your income\n"
                "Where you can, learn alongside your current job and move when you have evidence to show.",
    },
    {
        "slug": "reading-employment-trends", "category": "employment-trends",
        "title": "Reading an employment trend before you act on it",
        "summary": "Headlines move faster than hiring. Check the source, the place and the period.",
        "body": "## Ask who measured it\nPrefer official statistics and research that explains its method.\n\n"
                "## Ask where and when\nA trend in one country or city may not apply to yours, and last year's "
                "figures may already be stale.\n\n## Check it against vacancies\nSearch current openings in your "
                "location. They show what employers are asking for now.",
    },
    {
        "slug": "verify-before-you-pay", "category": "international-education",
        "title": "Studying abroad: what to verify before you pay",
        "summary": "Check the institution, the offer and the refund terms yourself.",
        "body": "## The institution\nConfirm it is recognised by the country's own authority.\n\n## The offer\n"
                "Read the conditions, deadlines and the deposit rules.\n\n## The money\n- Ask for total cost, "
                "not only tuition.\n- Get refund terms in writing, including what happens if a visa is refused.\n"
                "- Pay institutions through their official channels.\n\n## The visa\nUse the official government "
                "website for current requirements. No consultant can promise the outcome.",
    },
]

FAQS = [
    ("Do you guarantee a job, admission or visa?",
     "No. Employers, institutions and governments make those decisions. We provide guidance and support."),
    ("What do your services cost?",
     "Ask for a written quotation before paying. Published fee and refund information appears on the "
     "Disclaimer page."),
    ("Do I need an account to apply for a job?",
     "Yes. A candidate account keeps your resume and applications in one place and lets you withdraw."),
    ("Who sees my resume?",
     "Authorised GCB staff, and the employer for a job you apply to, after you give permission."),
    ("How do I book a counselling session?",
     "Use Book a Consultation and choose a preferred date and time. It is a request until we confirm it."),
    ("Can someone under 18 use the service?",
     "Accounts are for adults. A parent or guardian can book a session or send an enquiry for a student."),
    ("How do employers post vacancies?",
     "Register as an employer. After we verify your company you can submit vacancies, which we review before "
     "they appear."),
    ("How can I delete my data?",
     "Sign in and request deletion from your account, or use the privacy request form."),
]

PRIVACY = """Global Career Bureau (GCB) respects your privacy. This draft explains what this website collects and why. It must be reviewed by a qualified lawyer before it is relied upon.

## What we collect
- Account details: name, email address and a securely hashed password.
- Candidate details you choose to add: phone, location, experience, education, skills and resume.
- Employer details: company name, website, location and contact phone.
- Enquiries and bookings: what you type into our forms.
- Technical data: your network address is used briefly to limit abuse, and our hosting provider keeps server logs.

## Why we use it
To answer your enquiry, run your account, process job applications, arrange appointments, protect the website and meet legal duties. We send marketing only if you opt in, and you can withdraw at any time.

## Who receives it
- The employer for a job you apply to, after you consent.
- Authorised GCB staff.
- Service providers that host the website, store data or deliver email.
- Authorities where the law requires it.

Photographs on this site may load from images.unsplash.com, which receives your network address when your browser fetches them.

We do not sell personal data.

## Transfers outside your country
Our providers may process data in other countries. We will apply the safeguards the law requires.

## How long we keep it
- Closed enquiries and completed appointments: up to 24 months.
- Unsuccessful or withdrawn applications: up to 12 months.
- Accounts: until you ask us to delete them.

Records may be kept longer where the law requires.

## Your rights
You may ask to access, correct or delete your data, withdraw consent, or raise a complaint using the privacy request form or your account. Under India's Digital Personal Data Protection framework you may also approach the Data Protection Board of India after using our grievance process. People in the UK or the European Union have further rights under local law.

## Children
Accounts are for people aged 18 or over. Details about a student under 18 should be sent only by a parent or guardian.

## Security
We use encrypted connections in production, hashed passwords, access controls and private storage for resumes. No system is completely secure.
"""

TERMS = """These draft terms must be reviewed by a qualified lawyer before they are relied upon.

## Using the website
Give accurate information, keep your password private and do not misuse, copy or disrupt the service.

## Services
Guidance, recruitment support and education consultancy are provided on the scope, fees and refund terms agreed in writing. Nothing on this website is a promise of employment, admission, salary, scholarship or visa.

## Candidates
You confirm your resume and application are truthful and that you may share them.

## Employers
Vacancies must be genuine, lawful and non-discriminatory. Candidates must never be charged for a job offer. Candidate data may be used only for the role applied for. We may refuse or remove any listing or account.

## Third-party websites
We link to official and other external sites but do not control them.

## Liability
To the extent the law allows, GCB is not responsible for decisions made by employers, institutions or governments.

## Governing law
The laws of India apply. The courts with jurisdiction are to be named here after legal review.

## Changes
We may update these terms and will show the date of the latest version.
"""

COOKIES = """This website uses only cookies that are needed for it to work. It does not use advertising or analytics cookies, so it does not show a consent banner.

## Cookies we set
- sessionid: keeps you signed in and remembers your submission receipt. Expires after 24 hours.
- csrftoken: protects forms against forged requests. Expires after one year.
- messages: shows a short confirmation after an action, then is cleared.

## Your choices
You can block cookies in your browser, but signing in and submitting forms will stop working.

## If this changes
If analytics or marketing tools are added, this policy must be updated and consent requested before they load.
"""

DISCLAIMER = """## No guarantees
Global Career Bureau does not guarantee jobs, interviews, admissions, scholarships, salaries or visas.

## Not legal or immigration advice
Information here is general guidance. It is not legal, immigration or financial advice. GCB does not claim to be an authorised immigration adviser, a university representative or a government-approved recruitment agency unless the relevant registration is shown on this website.

## Accuracy
Rules, fees and deadlines change. Confirm them with the official source before acting.

## External links
Links to other websites are provided for convenience and are not endorsements.
"""

PAGES = [
    ("privacy-policy", "Privacy Policy", PRIVACY),
    ("terms-and-conditions", "Terms and Conditions", TERMS),
    ("cookie-policy", "Cookie Policy", COOKIES),
    ("disclaimer", "Disclaimer", DISCLAIMER),
]
