from datetime import datetime
from sqlalchemy import select, func
from sqlalchemy.orm import Session

from app.core.database import Base, engine, SessionLocal
from app.models import (
    AdminUser,
    AstrologerItem,
    MasterDropdown,
    MatrimonyEventItem,
    MemberProfile,
    Plan,
    SubscriptionPlanItem,
    Tenant,
    TenantSubscription,
)
from app.core.security import hash_password


DEFAULT_RELIGIONS = ["Hindu", "Christian", "Muslim", "Jain", "Sikh", "Inter-Religion"]

DEFAULT_CASTES = [
    "Vanniyar",
    "Gounder (Kongu Vellalar)",
    "Mukkulathor (Kallar / Maravar / Agamudayar)",
    "Nadar",
    "Pillai / Vellalar",
    "Mudaliar",
    "Chettiar (Nagarathar)",
    "Brahmin (Iyer / Iyengar)",
    "Devendra Kula Vellalar",
    "Adi Dravidar",
    "Naidu / Nayakar",
    "Reddy",
    "Viswakarma / Achari",
    "Sourashtra",
    "Yadav / Konar",
    "Thevar",
    "Vanjara",
    "Parkavakulam (Udayar)",
    "Inter-caste",
    "Don't Wish to Disclose / Caste No Bar",
]

DEFAULT_RASIS = [
    "Mesham (Aries)",
    "Rishabham (Taurus)",
    "Mithunam (Gemini)",
    "Kadagam (Cancer)",
    "Simmam (Leo)",
    "Kanni (Virgo)",
    "Thulaam (Libra)",
    "Viruchigam (Scorpio)",
    "Dhanusu (Sagittarius)",
    "Magaram (Capricorn)",
    "Kumbam (Aquarius)",
    "Meenam (Pisces)",
]

DEFAULT_NAKSHATRAS = [
    "Ashwini",
    "Bharani",
    "Krittika",
    "Rohini",
    "Mrigashirsha",
    "Arudra",
    "Punarvasu",
    "Pushya",
    "Ashlesha",
    "Magha",
    "Purva Phalguni (Pooram)",
    "Uttara Phalguni (Uthiram)",
    "Hasta",
    "Chitra",
    "Swati",
    "Vishakha",
    "Anuradha (Anusham)",
    "Jyeshta (Kettai)",
    "Moola",
    "Purva Ashadha (Pooradam)",
    "Uttara Ashadha (Uthiradam)",
    "Shravana (Thiruvonam)",
    "Dhanishta (Avittam)",
    "Shatabhisha (Sadhayam)",
    "Purva Bhadrapada (Poorattathi)",
    "Uttara Bhadrapada (Uthirattathi)",
    "Revati",
]

DEFAULT_LAGNAMS = [
    "Mesham",
    "Rishabham",
    "Mithunam",
    "Kadagam",
    "Simmam",
    "Kanni",
    "Thulaam",
    "Viruchigam",
    "Dhanusu",
    "Magaram",
    "Kumbam",
    "Meenam",
]

DEFAULT_DOSHAMS = [
    "No Dosham (Sevvai/Rahu/Ketu Free)",
    "Sevvai Dosham (Chevva)",
    "Rahu/Ketu Dosham",
    "Kala Sarpa Dosham",
    "Puthra Dosham",
    "Sarpa Dosham",
]

DEFAULT_DISTRICTS = [
    "Chennai",
    "Coimbatore",
    "Madurai",
    "Tiruchirappalli",
    "Salem",
    "Tirunelveli",
    "Erode",
    "Vellore",
    "Thanjavur",
    "Kanchipuram",
    "Tiruppur",
    "Dindigul",
    "Cuddalore",
    "Kanyakumari",
    "Thiruvallur",
    "Chengalpattu",
    "Theni",
    "Virudhunagar",
]

DEFAULT_EDUCATION = [
    "B.E / B.Tech",
    "M.E / M.Tech",
    "MBBS / MD / MS",
    "B.Sc / M.Sc",
    "B.Com / M.Com",
    "MBA / PGDM",
    "B.A / M.A",
    "BCA / MCA",
    "Diploma / ITI",
    "Ph.D / Doctorate",
    "Others",
]

DEFAULT_OCCUPATIONS = [
    "Software Professional",
    "Government / PSU",
    "Doctor / Medical",
    "Teacher / Professor",
    "Bank / Finance",
    "Business / Entrepreneur",
    "Civil Engineer / Architecture",
    "Defense / Armed Forces",
    "Legal Professional",
    "Agriculture / Farming",
    "Private Executive",
    "Others",
]

DEFAULT_INCOMES = [
    "Below ₹3 Lakhs",
    "₹3 Lakhs - ₹5 Lakhs",
    "₹5 Lakhs - ₹8 Lakhs",
    "₹8 Lakhs - ₹12 Lakhs",
    "₹12 Lakhs - ₹20 Lakhs",
    "₹20 Lakhs - ₹35 Lakhs",
    "Above ₹35 Lakhs",
]

DEFAULT_FAMILY_VALUES = ["Traditional", "Moderate", "Liberal"]
DEFAULT_FOOD_HABITS = ["Vegetarian", "Non-Vegetarian", "Eggetarian", "Vegan"]
DEFAULT_MARITAL_STATUS = ["Never Married", "Divorced", "Widowed", "Awaiting Divorce"]


def seed_database():
    """Ensure database tables are created and initial domain master data & profiles are seeded."""
    Base.metadata.create_all(bind=engine)
    db: Session = SessionLocal()
    try:
        # 1. Ensure Tenant & Admin
        tenant = db.scalar(select(Tenant).limit(1))
        if not tenant:
            tenant = Tenant(
                business_name="TN Matrimony Premium",
                owner_name="Administrator",
                email="admin@matrimony.com",
                mobile="+91 9876543210",
                district="Chennai",
                domain="tnmatrimony.com",
                status="active",
            )
            db.add(tenant)
            db.flush()

            admin = AdminUser(
                tenant_id=tenant.id,
                email="admin@matrimony.com",
                full_name="System Administrator",
                password_hash=hash_password("admin12345678"),
                role="tenant_admin",
                permissions=["*"],
                is_active=True,
            )
            db.add(admin)
            db.commit()

        tenant_id = tenant.id

        # 2. Master Dropdowns
        if db.scalar(select(func.count(MasterDropdown.id)).where(MasterDropdown.tenant_id == tenant_id)) == 0:
            category_maps = [
                ("religion", DEFAULT_RELIGIONS),
                ("caste", DEFAULT_CASTES),
                ("rasi", DEFAULT_RASIS),
                ("nakshatra", DEFAULT_NAKSHATRAS),
                ("lagnam", DEFAULT_LAGNAMS),
                ("dosham", DEFAULT_DOSHAMS),
                ("district", DEFAULT_DISTRICTS),
                ("education", DEFAULT_EDUCATION),
                ("occupation", DEFAULT_OCCUPATIONS),
                ("income", DEFAULT_INCOMES),
                ("family_value", DEFAULT_FAMILY_VALUES),
                ("food_habit", DEFAULT_FOOD_HABITS),
                ("marital_status", DEFAULT_MARITAL_STATUS),
            ]
            for cat, items in category_maps:
                for idx, label in enumerate(items):
                    db.add(
                        MasterDropdown(
                            tenant_id=tenant_id,
                            category=cat,
                            code=label.lower().replace(" ", "_").replace("/", "_").replace("-", "_")[:50],
                            label=label,
                            display_order=idx + 1,
                            is_active=True,
                        )
                    )
            db.commit()

        # 3. Subscription Plans
        if db.scalar(select(func.count(SubscriptionPlanItem.id)).where(SubscriptionPlanItem.tenant_id == tenant_id)) == 0:
            plans = [
                SubscriptionPlanItem(
                    tenant_id=tenant_id,
                    code="free",
                    name="Free Starter",
                    price_str="₹0",
                    price_paise=0,
                    duration_str="Lifetime",
                    duration_days=3650,
                    description="Basic access to browse profiles and send daily interests.",
                    features=[
                        "Create & Manage Profile",
                        "Browse Unlimited Profiles",
                        "Send 5 Interests Per Day",
                        "Basic Search Filters",
                        "View Porutham Compatibility",
                    ],
                    contact_unlock_limit=0,
                    interest_limit=5,
                    is_popular=False,
                    badge_text="",
                ),
                SubscriptionPlanItem(
                    tenant_id=tenant_id,
                    code="silver",
                    name="Silver Classic",
                    price_str="₹2,499",
                    price_paise=249900,
                    duration_str="3 Months",
                    duration_days=90,
                    description="Ideal for active job and match seekers.",
                    features=[
                        "All Free Plan Features",
                        "Unlock 25 Contact Numbers & Emails",
                        "Send Unlimited Interests",
                        "Chat with Accepted Matches",
                        "Advanced District & Horoscope Filters",
                        "Highlighted Profile Badge",
                    ],
                    contact_unlock_limit=25,
                    interest_limit=999,
                    is_popular=True,
                    badge_text="POPULAR",
                ),
                SubscriptionPlanItem(
                    tenant_id=tenant_id,
                    code="gold",
                    name="Gold Premium",
                    price_str="₹4,999",
                    price_paise=499000,
                    duration_str="6 Months",
                    duration_days=180,
                    description="Maximum contact unlocks and high profile visibility.",
                    features=[
                        "All Silver Plan Features",
                        "Unlock 60 Contact Numbers",
                        "Direct Phone & WhatsApp Calling",
                        "Top Search Rank Placement",
                        "Dedicated Relationship Advisor Support",
                        "Horoscope Matching Detailed Report PDF",
                    ],
                    contact_unlock_limit=60,
                    interest_limit=999,
                    is_popular=False,
                    badge_text="BEST VALUE",
                ),
                SubscriptionPlanItem(
                    tenant_id=tenant_id,
                    code="diamond",
                    name="VIP Diamond Multi-Tenant",
                    price_str="₹8,999",
                    price_paise=899900,
                    duration_str="12 Months",
                    duration_days=365,
                    description="Complete personalized matchmaking with agent assistance.",
                    features=[
                        "Unlimited Contact Unlocks",
                        "Personal Matchmaker Assigned",
                        "Handpicked Daily Verified Profiles",
                        "Free Astrology Consultation Session",
                        "VIP Profile Tag & Priority Customer Support",
                    ],
                    contact_unlock_limit=999,
                    interest_limit=999,
                    is_popular=False,
                    badge_text="VIP",
                ),
            ]
            db.add_all(plans)
            db.commit()

        # 4. Events
        if db.scalar(select(func.count(MatrimonyEventItem.id)).where(MatrimonyEventItem.tenant_id == tenant_id)) == 0:
            events = [
                MatrimonyEventItem(
                    tenant_id=tenant_id,
                    title="Mega Tamil Matrimony Swayamvaram 2026",
                    category="Grand On-Site Meet",
                    description="Join over 2,000 verified Tamil brides, grooms, and families under one roof in Chennai.",
                    event_date="15 Dec 2026",
                    event_time="09:00 AM - 05:00 PM",
                    venue="Chennai Trade Centre, Nandambakkam",
                    district="Chennai",
                    image_url="https://images.unsplash.com/photo-1519741497674-611481863552?auto=format&fit=crop&q=80&w=600",
                    entry_fee=499.0,
                ),
                MatrimonyEventItem(
                    tenant_id=tenant_id,
                    title="Kongu & Pillai Community Virtual Meetup",
                    category="Online Video Meet",
                    description="Exclusive moderated virtual interactive session for engineering & IT professionals.",
                    event_date="20 Dec 2026",
                    event_time="06:00 PM - 08:30 PM",
                    venue="Zoom Live Portal",
                    district="Coimbatore",
                    image_url="https://images.unsplash.com/photo-1511795409834-ef04bbd61622?auto=format&fit=crop&q=80&w=600",
                    entry_fee=0.0,
                ),
            ]
            db.add_all(events)
            db.commit()

        # 5. Astrologers
        if db.scalar(select(func.count(AstrologerItem.id)).where(AstrologerItem.tenant_id == tenant_id)) == 0:
            astrologers = [
                AstrologerItem(
                    tenant_id=tenant_id,
                    name="Dr. Madurai Swaminathan Sastrigal",
                    title="Senior Vedic Astrologer & Jathagam Specialist",
                    experience_years=32,
                    languages=["Tamil", "English", "Sanskrit"],
                    rating=4.9,
                    review_count=420,
                    fee_per_consultation=500.0,
                    photo_url="https://images.unsplash.com/photo-1506794778202-cad84cf45f1d?auto=format&fit=crop&q=80&w=400",
                    available_slots=["10:00 AM", "11:30 AM", "03:00 PM", "05:30 PM"],
                ),
                AstrologerItem(
                    tenant_id=tenant_id,
                    name="Gurukkal Sundara Jothidar",
                    title="Traditional 10 Porutham & Sevvai Dosham Expert",
                    experience_years=24,
                    languages=["Tamil"],
                    rating=4.8,
                    review_count=310,
                    fee_per_consultation=350.0,
                    photo_url="https://images.unsplash.com/photo-1472099645785-5658abf4ff4e?auto=format&fit=crop&q=80&w=400",
                    available_slots=["02:00 PM", "04:00 PM", "06:00 PM"],
                ),
            ]
            db.add_all(astrologers)
            db.commit()

        # 6. Seed Initial Rich Profiles
        if db.scalar(select(func.count(MemberProfile.id)).where(MemberProfile.tenant_id == tenant_id)) == 0:
            profiles = [
                MemberProfile(
                    tenant_id=tenant_id,
                    matrimony_id="TNM99201",
                    full_name="Karthik Subramanian",
                    gender="Groom",
                    email="karthik.s@example.com",
                    mobile="+91 9876543210",
                    age=28,
                    height_cm=178,
                    weight="72 kg",
                    marital_status="Never Married",
                    mother_tongue="Tamil",
                    profile_created_by="Self",
                    religion="Hindu",
                    community="Pillai / Vellalar",
                    sub_community="Saiva Pillai",
                    caste="Pillai",
                    native_district="Madurai",
                    education="B.E / B.Tech (Computer Science)",
                    college="College of Engineering, Guindy (CEG)",
                    profession="Software Professional (Senior Tech Lead)",
                    company="Zoho Corporation",
                    employment_type="Full Time",
                    work_location="Chennai",
                    annual_income="₹18 Lakhs - ₹25 Lakhs",
                    district="Chennai",
                    taluk="Velachery",
                    native_place="Madurai East",
                    current_location="Velachery, Chennai",
                    city="Chennai",
                    father_name="Subramanian Pillai",
                    father_occupation="Retired Bank Manager (SBI)",
                    mother_name="Kalyani Subramanian",
                    mother_occupation="Home Maker",
                    brothers_count=1,
                    sisters_count=0,
                    family_type="Nuclear Family",
                    family_status="Upper Middle Class",
                    family_values="Traditional",
                    food_habits="Vegetarian",
                    about_me="Warm-hearted, career-oriented software professional residing in Chennai with roots in Madurai. I value traditional Tamil family ethics combined with modern progressive thinking.",
                    partner_expectations="Looking for an educated, understanding Tamil bride (24-27 years) from a well-settled family. Should respect family values.",
                    profile_photo="https://images.unsplash.com/photo-1507003211169-0a1dd7228f2d?auto=format&fit=crop&q=80&w=400",
                    photos_list=[
                        "https://images.unsplash.com/photo-1507003211169-0a1dd7228f2d?auto=format&fit=crop&q=80&w=400",
                        "https://images.unsplash.com/photo-1500648767791-00dcc994a43e?auto=format&fit=crop&q=80&w=400",
                    ],
                    rasi="Mesham (Aries)",
                    nakshatra="Ashwini",
                    padham="2nd Padham",
                    lagnam="Simmam",
                    dosham="No Dosham (Sevvai/Rahu/Ketu Free)",
                    birth_time="06:45 AM",
                    birth_place="Madurai",
                    is_verified=True,
                    is_premium=True,
                    verification_status="approved",
                    subscription_tier="gold",
                    contact_views_remaining=60,
                    compatibility_percentage=92,
                    profile_completion_percentage=95,
                    profile_views_count=384,
                    interest_received_count=26,
                ),
                MemberProfile(
                    tenant_id=tenant_id,
                    matrimony_id="TNM88491",
                    full_name="Priya Sundaram",
                    gender="Bride",
                    email="priya.s@example.com",
                    mobile="+91 9876543211",
                    age=26,
                    height_cm=165,
                    weight="56 kg",
                    marital_status="Never Married",
                    mother_tongue="Tamil",
                    profile_created_by="Father",
                    religion="Hindu",
                    community="Pillai / Vellalar",
                    sub_community="Saiva Pillai",
                    caste="Pillai",
                    native_district="Madurai",
                    education="M.Sc Data Analytics",
                    college="PSG College of Technology",
                    profession="Data Scientist",
                    company="Cognizant",
                    employment_type="Full Time",
                    work_location="Coimbatore",
                    annual_income="₹12 Lakhs - ₹15 Lakhs",
                    district="Coimbatore",
                    taluk="Coimbatore South",
                    native_place="Melur, Madurai",
                    current_location="Peelamedu, Coimbatore",
                    city="Coimbatore",
                    father_name="Sundaram Pillai",
                    father_occupation="Government Auditor",
                    mother_name="Meenakshi Sundaram",
                    mother_occupation="School Principal",
                    brothers_count=0,
                    sisters_count=1,
                    family_type="Nuclear Family",
                    family_status="Upper Middle Class",
                    family_values="Traditional",
                    food_habits="Vegetarian",
                    about_me="Creative and independent soft-spoken girl with strong cultural roots in Madurai. Loves Bharatanatyam, reading Tamil literature, and classical concerts.",
                    partner_expectations="Seeking a well-educated Tamil groom with good career stability and strong moral values.",
                    profile_photo="https://images.unsplash.com/photo-1534528741775-53994a69daeb?auto=format&fit=crop&q=80&w=400",
                    photos_list=[
                        "https://images.unsplash.com/photo-1534528741775-53994a69daeb?auto=format&fit=crop&q=80&w=400",
                        "https://images.unsplash.com/photo-1517841905240-472988babdf9?auto=format&fit=crop&q=80&w=400",
                    ],
                    rasi="Simmam (Leo)",
                    nakshatra="Purva Phalguni (Pooram)",
                    padham="1st Padham",
                    lagnam="Kanni",
                    dosham="No Dosham (Sevvai/Rahu/Ketu Free)",
                    birth_time="08:15 AM",
                    birth_place="Madurai",
                    is_verified=True,
                    is_premium=True,
                    verification_status="approved",
                    subscription_tier="silver",
                    contact_views_remaining=25,
                    compatibility_percentage=94,
                    profile_completion_percentage=92,
                    profile_views_count=290,
                    interest_received_count=31,
                ),
                MemberProfile(
                    tenant_id=tenant_id,
                    matrimony_id="TNM88492",
                    full_name="Kavitha Natarajan",
                    gender="Bride",
                    email="kavitha.n@example.com",
                    mobile="+91 9876543212",
                    age=25,
                    height_cm=160,
                    weight="52 kg",
                    marital_status="Never Married",
                    mother_tongue="Tamil",
                    profile_created_by="Mother",
                    religion="Hindu",
                    community="Gounder (Kongu Vellalar)",
                    sub_community="Kongu Gounder",
                    caste="Gounder (Kongu Vellalar)",
                    native_district="Erode",
                    education="B.E Electronics & Communication",
                    college="Amrita Vishwa Vidyapeetham",
                    profession="Hardware Design Engineer",
                    company="Robert Bosch",
                    employment_type="Full Time",
                    work_location="Coimbatore",
                    annual_income="₹10 Lakhs - ₹12 Lakhs",
                    district="Erode",
                    taluk="Gobichettipalayam",
                    native_place="Gobichettipalayam",
                    current_location="Saravanampatti, Coimbatore",
                    city="Erode",
                    father_name="Natarajan Gounder",
                    father_occupation="Agriculturalist & Textile Business",
                    mother_name="Deivanai Natarajan",
                    mother_occupation="Home Maker",
                    brothers_count=1,
                    sisters_count=0,
                    family_type="Joint Family",
                    family_status="Affluent",
                    family_values="Moderate",
                    food_habits="Non-Vegetarian",
                    about_me="Friendly, down-to-earth person from a respected agricultural business family in Erode.",
                    partner_expectations="Looking for a caring partner from Gounder / Kongu community with mutual respect.",
                    profile_photo="https://images.unsplash.com/photo-1524504388940-b1c1722653e1?auto=format&fit=crop&q=80&w=400",
                    photos_list=["https://images.unsplash.com/photo-1524504388940-b1c1722653e1?auto=format&fit=crop&q=80&w=400"],
                    rasi="Rishabham (Taurus)",
                    nakshatra="Rohini",
                    padham="3rd Padham",
                    lagnam="Mesham",
                    dosham="Sevvai Dosham (Chevva)",
                    birth_time="10:30 AM",
                    birth_place="Erode",
                    is_verified=True,
                    is_premium=False,
                    verification_status="approved",
                    subscription_tier="free",
                    contact_views_remaining=0,
                    compatibility_percentage=88,
                    profile_completion_percentage=88,
                    profile_views_count=145,
                    interest_received_count=12,
                ),
            ]
            db.add_all(profiles)
            db.commit()

    finally:
        db.close()
