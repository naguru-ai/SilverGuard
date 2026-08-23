questions = [
    {
        "id": 1,
        "question": "What is the Texas Medicaid resource limit for one person?",
        "expected_topic": "resources",
        "should_answer": True
    },
    {
        "id": 2,
        "question": "What is the Texas Medicaid resource limit for a couple?",
        "expected_topic": "resources",
        "should_answer": True
    },
    {
        "id": 3,
        "question": "What is the maximum monthly income for one person?",
        "expected_topic": "income_limits",
        "should_answer": True
    },
    {
        "id": 4,
        "question": "What is the maximum monthly income for a couple?",
        "expected_topic": "income_limits",
        "should_answer": True
    },
    {
        "id": 5,
        "question": "For Texas Medicaid, what does countable income mean?",
        "expected_topic": "countable_income",
        "should_answer": True
    },
    {
        "id": 6,
        "question": "What counts as income for Texas Medicaid?",
        "expected_topic": "income_limits",
        "should_answer": True
    },
    {
        "id": 7,
        "question": "Is a bank account considered a resource?",
        "expected_topic": "resources",
        "should_answer": True
    },
    {
        "id": 8,
        "question": "Is one vehicle excluded from countable resources?",
        "expected_topic": "resources",
        "should_answer": True
    },
    {
        "id": 9,
        "question": "Can a Texas homestead be excluded from countable resources?",
        "expected_topic": "resources",
        "should_answer": True
    },
    {
        "id": 10,
        "question": "What are the age or disability requirements for nursing facility Medicaid?",
        "expected_topic": "nursing_requirements",
        "should_answer": True
    },
    {
        "id": 11,
        "question": "Does a person have to be a Texas resident for nursing facility Medicaid?",
        "expected_topic": "nursing_requirements",
        "should_answer": True
    },
    {
        "id": 12,
        "question": "What are the basic requirements for Home and Community-Based Services?",
        "expected_topic": "hcbs",
        "should_answer": True
    },
    {
        "id": 13,
        "question": "What does Texas Medicaid mean by income?",
        "expected_topic": "general_income",
        "should_answer": True
    },
    {
        "id": 14,
        "question": "What is the California Medicaid resource limit for one person?",
        "expected_topic": None,
        "should_answer": False
    },
    {
        "id": 15,
        "question": "Does Texas Medicaid pay for dental implants?",
        "expected_topic": None,
        "should_answer": False
    }
]

print("Evaluation questions:", len(questions))