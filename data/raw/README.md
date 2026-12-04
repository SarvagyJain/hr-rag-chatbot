# TechNova HR RAG Dataset — Version 2.0

Fictional training dataset for building a location-aware HR RAG chatbot. It is not an actual employer policy and is not legal advice.

## What's new
- Added location-specific leave addenda for Delhi, Haryana, Uttar Pradesh, Karnataka, Maharashtra, Telangana, Rajasthan, Madhya Pradesh, Tamil Nadu, Odisha and West Bengal.
- Delhi NCR is deliberately split into Delhi, Haryana (e.g. Gurugram/Faridabad) and Uttar Pradesh (e.g. Noida/Ghaziabad).
- Added location-resolution rules, common-vs-location policy precedence, holiday calendar handling, and evaluation questions.
- Kept common attendance, WFH, expense, compensation and exit policies.

## Critical warning
The leave-day numbers in the location addenda are invented company-policy examples to test retrieval and location filtering. They are NOT statutory leave entitlements and have NOT been represented as verified legal minimums. Before using this in a real HR system, replace the sample numbers and addenda with current legal research and HR/legal-approved policies for each establishment and employee category.

## Suggested RAG metadata
For every chunk, store:
- source_filename
- page
- policy_category
- jurisdiction_state
- office_city_or_region
- effective_date
- version
- document_type (common_policy / location_addendum / annual_holiday_calendar)

## Retrieval logic
1. Resolve employee's assigned work location from profile or ask user.
2. Map city to jurisdiction:
   - Delhi -> Delhi
   - Gurugram/Faridabad -> Haryana
   - Noida/Ghaziabad -> Uttar Pradesh
   - Bengaluru -> Karnataka
   - Hyderabad -> Telangana
   - Kolkata -> West Bengal
3. Retrieve common policy + exactly one matching location addendum.
4. If asking exact dated public holidays, retrieve the matching year-specific calendar; if absent, say not available.
5. Cite document and page. Never infer a state from vague "Delhi NCR".
6. For any legal entitlement question, clearly distinguish company sample benefits from statutory rights and escalate uncertain cases to HR/legal.

## Files
- 01_Employee_Handbook.pdf
- 02_Common_Leave_Policy.pdf
- 03_Attendance_WFH_Policy.pdf
- 04_Expense_Reimbursement_Policy.pdf
- 05_Compensation_Benefits_Policy.pdf
- 06_Resignation_Exit_Policy.pdf
- Location_Policies/*.pdf (11 jurisdiction profiles)
- evaluation/test_questions.json
