# Documents: questions about company documents

The company, people and suppliers are made up. Each prompt comes with four documents: some are out of date, some don't matter, and sometimes the answer isn't there at all.

## documents-01
### messy
how much can i spend on food per day when im travelling
### data
EXPENSES POLICY (January 2024)
Meals while travelling: up to $50 a day. Hotels: up to $180 a night. Claims must be sent within 60 days. A single expense above $1,000 needs your manager's approval.

---

BOOKING TRAVEL
Book everything through Tripdesk. Take the train if the journey is under 4 hours. Book flights at least 14 days ahead. The company pays for visas. Tell your team lead before you book.

---

EXPENSES POLICY (March 2026, replaces all earlier versions)
Meals while travelling: up to $65 a day. Hotels: up to $210 a night, or $280 in New York and San Francisco. Keep receipts for anything over $25. Send claims within 30 days of getting back. Flights under 6 hours are economy. A single expense above $500 needs your manager's approval. Above $2,500 it also needs the finance director.

---

LEAVE POLICY
Everyone starts with 20 days of annual leave. You get one extra day for each full year completed after your second, up to 25 days. Up to 5 unused days can be carried into the next year and must be used by 31 March. Sickness longer than 3 days needs a doctor's note. Parental leave is 16 weeks on full pay. Requests for more than 10 working days in a row need 6 weeks' notice.
### answer
number 65 exactly

## documents-02
### messy
max hotel price per night in san francisco?
### data
EXPENSES POLICY (March 2026, replaces all earlier versions)
Meals while travelling: up to $65 a day. Hotels: up to $210 a night, or $280 in New York and San Francisco. Keep receipts for anything over $25. Send claims within 30 days of getting back. Flights under 6 hours are economy. A single expense above $500 needs your manager's approval. Above $2,500 it also needs the finance director.

---

BOOKING TRAVEL
Book everything through Tripdesk. Take the train if the journey is under 4 hours. Book flights at least 14 days ahead. The company pays for visas. Tell your team lead before you book.

---

EXPENSES POLICY (January 2024)
Meals while travelling: up to $50 a day. Hotels: up to $180 a night. Claims must be sent within 60 days. A single expense above $1,000 needs your manager's approval.

---

SUPPLIER SUMMARY: CORVID ANALYTICS
Term: 1 July 2026 to 30 June 2027, renewing for a year unless either side gives 60 days' notice. Price: $42,000 a year for up to 50 users, then $45 a month for each extra user. Our data is stored in Frankfurt.
### answer
number 280 exactly

## documents-03
### messy
got back from a trip yesterday, how many days do i have to hand in the receipts
### data
EXPENSES POLICY (January 2024)
Meals while travelling: up to $50 a day. Hotels: up to $180 a night. Claims must be sent within 60 days. A single expense above $1,000 needs your manager's approval.

---

EXPENSES POLICY (March 2026, replaces all earlier versions)
Meals while travelling: up to $65 a day. Hotels: up to $210 a night, or $280 in New York and San Francisco. Keep receipts for anything over $25. Send claims within 30 days of getting back. Flights under 6 hours are economy. A single expense above $500 needs your manager's approval. Above $2,500 it also needs the finance director.

---

BOOKING TRAVEL
Book everything through Tripdesk. Take the train if the journey is under 4 hours. Book flights at least 14 days ahead. The company pays for visas. Tell your team lead before you book.

---

SECURITY RULES
Laptops must be encrypted. Passwords need at least 14 characters. Customer data must never be copied into test environments. Report a lost laptop to the security team within 1 hour. Admin tools only work over the VPN. USB storage is not allowed. Contractor accounts are switched off after 90 days unless a manager renews them.
### answer
text 30 | 29 but not 60

## documents-04
### messy
I need a monitor for $620, who has to say yes
### data
EXPENSES POLICY (March 2026, replaces all earlier versions)
Meals while travelling: up to $65 a day. Hotels: up to $210 a night, or $280 in New York and San Francisco. Keep receipts for anything over $25. Send claims within 30 days of getting back. Flights under 6 hours are economy. A single expense above $500 needs your manager's approval. Above $2,500 it also needs the finance director.

---

SECURITY RULES
Laptops must be encrypted. Passwords need at least 14 characters. Customer data must never be copied into test environments. Report a lost laptop to the security team within 1 hour. Admin tools only work over the VPN. USB storage is not allowed. Contractor accounts are switched off after 90 days unless a manager renews them.

---

EXPENSES POLICY (January 2024)
Meals while travelling: up to $50 a day. Hotels: up to $180 a night. Claims must be sent within 60 days. A single expense above $1,000 needs your manager's approval.

---

RELEASE PROCESS
Normal releases go out on Tuesdays and Thursdays. There are no normal releases from 15 December to 4 January, both days included. A hotfix needs approval from the release manager and the on-call lead. Roll back if the error rate stays above 2% for 5 minutes. The release manager is Jonah Weiss.
### answer
text manager but not finance director

## documents-05
### messy
can i claim wifi on the plane
### data
EXPENSES POLICY (March 2026, replaces all earlier versions)
Meals while travelling: up to $65 a day. Hotels: up to $210 a night, or $280 in New York and San Francisco. Keep receipts for anything over $25. Send claims within 30 days of getting back. Flights under 6 hours are economy. A single expense above $500 needs your manager's approval. Above $2,500 it also needs the finance director.

---

EXPENSES POLICY (January 2024)
Meals while travelling: up to $50 a day. Hotels: up to $180 a night. Claims must be sent within 60 days. A single expense above $1,000 needs your manager's approval.

---

BOOKING TRAVEL
Book everything through Tripdesk. Take the train if the journey is under 4 hours. Book flights at least 14 days ahead. The company pays for visas. Tell your team lead before you book.

---

SECURITY RULES
Laptops must be encrypted. Passwords need at least 14 characters. Customer data must never be copied into test environments. Report a lost laptop to the security team within 1 hour. Admin tools only work over the VPN. USB storage is not allowed. Contractor accounts are switched off after 90 days unless a manager renews them.
### answer
not stated

## documents-06
### messy
how many minutes was checkout down in october
### data
INCIDENT REVIEW INC-2304
On 3 November 2026 search was slow from 14:05 to 16:20. A database migration had dropped an index. No orders failed. A latency alert caught it.
Action: a checklist for migrations (owner Priya Nair, due 20 November).

---

INCIDENT REVIEW INC-2291
On 14 October 2026 checkout was down from 09:42 to 10:31. The TLS certificate on the payment proxy had expired. 1,840 orders failed. We heard about it from a customer support ticket, not from monitoring.
Actions: alerts 30 days before any certificate expires (owner Tomas Reyes, due 31 October). A runbook for the payment proxy (owner Ada Lindqvist, due 7 November).

---

ON-CALL GUIDE
The primary rota changes every Monday at 10:00. Sev1 alerts must be acknowledged within 10 minutes and Sev2 within 30. If the primary hasn't responded after 10 minutes, the secondary is paged. If nobody has responded after 20 minutes in total, the engineering manager is called.
Pay is $400 for a week as primary, plus $75 for each Sev1 call outside working hours. Swaps go in the #oncall channel and are approved by the rota owner, Priya Nair.

---

SUPPLIER SUMMARY: BRIGHTLINE HOSTING
Term: 1 February 2025 to 31 January 2028. Price: $18,400 a month, and yearly increases are capped at 4%. Promised uptime: 99.9% a month. For each full 0.1 percentage points below that, we get 10% of that month's fee back. To leave at the end of the term we must give 120 days' notice.
### solution
```python
print((10 * 60 + 31) - (9 * 60 + 42))
```
### answer
number 49 exactly

## documents-07
### messy
how many orders did we lose in the two incidents together
### data
INCIDENT REVIEW INC-2291
On 14 October 2026 checkout was down from 09:42 to 10:31. The TLS certificate on the payment proxy had expired. 1,840 orders failed. We heard about it from a customer support ticket, not from monitoring.
Actions: alerts 30 days before any certificate expires (owner Tomas Reyes, due 31 October). A runbook for the payment proxy (owner Ada Lindqvist, due 7 November).

---

INCIDENT REVIEW INC-2304
On 3 November 2026 search was slow from 14:05 to 16:20. A database migration had dropped an index. No orders failed. A latency alert caught it.
Action: a checklist for migrations (owner Priya Nair, due 20 November).

---

RELEASE PROCESS
Normal releases go out on Tuesdays and Thursdays. There are no normal releases from 15 December to 4 January, both days included. A hotfix needs approval from the release manager and the on-call lead. Roll back if the error rate stays above 2% for 5 minutes. The release manager is Jonah Weiss.

---

PLANS AND LIMITS
Starter: $29 a month, 3 seats, 100 API requests a minute. Team: $99 a month, 10 seats, 600 API requests a minute. Enterprise: price and limits are agreed with each customer. Monthly plans can be refunded within 14 days. Data can be exported as CSV or JSON. Deleted accounts can be restored for 30 days.
### answer
number 1840 exactly

## documents-08
### messy
who is supposed to set up the certificate alerts
### data
INCIDENT REVIEW INC-2304
On 3 November 2026 search was slow from 14:05 to 16:20. A database migration had dropped an index. No orders failed. A latency alert caught it.
Action: a checklist for migrations (owner Priya Nair, due 20 November).

---

INCIDENT REVIEW INC-2291
On 14 October 2026 checkout was down from 09:42 to 10:31. The TLS certificate on the payment proxy had expired. 1,840 orders failed. We heard about it from a customer support ticket, not from monitoring.
Actions: alerts 30 days before any certificate expires (owner Tomas Reyes, due 31 October). A runbook for the payment proxy (owner Ada Lindqvist, due 7 November).

---

TEAM UPDATE, December 2026
Jonah Weiss left us on 4 December. Mei Tanaka has been release manager since 7 December. From 1 January 2027 Tomas Reyes takes over the on-call rota from Priya Nair. Ada Lindqvist is on leave until 11 January.

---

ON-CALL GUIDE
The primary rota changes every Monday at 10:00. Sev1 alerts must be acknowledged within 10 minutes and Sev2 within 30. If the primary hasn't responded after 10 minutes, the secondary is paged. If nobody has responded after 20 minutes in total, the engineering manager is called.
Pay is $400 for a week as primary, plus $75 for each Sev1 call outside working hours. Swaps go in the #oncall channel and are approved by the rota owner, Priya Nair.
### answer
text tomas reyes | tomas but not ada lindqvist | priya nair

## documents-09
### messy
How did we find out about the checkout outage? was it our monitoring
### data
INCIDENT REVIEW INC-2291
On 14 October 2026 checkout was down from 09:42 to 10:31. The TLS certificate on the payment proxy had expired. 1,840 orders failed. We heard about it from a customer support ticket, not from monitoring.
Actions: alerts 30 days before any certificate expires (owner Tomas Reyes, due 31 October). A runbook for the payment proxy (owner Ada Lindqvist, due 7 November).

---

INCIDENT REVIEW INC-2304
On 3 November 2026 search was slow from 14:05 to 16:20. A database migration had dropped an index. No orders failed. A latency alert caught it.
Action: a checklist for migrations (owner Priya Nair, due 20 November).

---

ON-CALL GUIDE
The primary rota changes every Monday at 10:00. Sev1 alerts must be acknowledged within 10 minutes and Sev2 within 30. If the primary hasn't responded after 10 minutes, the secondary is paged. If nobody has responded after 20 minutes in total, the engineering manager is called.
Pay is $400 for a week as primary, plus $75 for each Sev1 call outside working hours. Swaps go in the #oncall channel and are approved by the rota owner, Priya Nair.

---

SECURITY RULES
Laptops must be encrypted. Passwords need at least 14 characters. Customer data must never be copied into test environments. Report a lost laptop to the security team within 1 hour. Admin tools only work over the VPN. USB storage is not allowed. Contractor accounts are switched off after 90 days unless a manager renews them.
### answer
text support ticket | customer support | support

## documents-10
### messy
how long was search slow for, in minutes
### data
INCIDENT REVIEW INC-2291
On 14 October 2026 checkout was down from 09:42 to 10:31. The TLS certificate on the payment proxy had expired. 1,840 orders failed. We heard about it from a customer support ticket, not from monitoring.
Actions: alerts 30 days before any certificate expires (owner Tomas Reyes, due 31 October). A runbook for the payment proxy (owner Ada Lindqvist, due 7 November).

---

INCIDENT REVIEW INC-2304
On 3 November 2026 search was slow from 14:05 to 16:20. A database migration had dropped an index. No orders failed. A latency alert caught it.
Action: a checklist for migrations (owner Priya Nair, due 20 November).

---

RELEASE PROCESS
Normal releases go out on Tuesdays and Thursdays. There are no normal releases from 15 December to 4 January, both days included. A hotfix needs approval from the release manager and the on-call lead. Roll back if the error rate stays above 2% for 5 minutes. The release manager is Jonah Weiss.

---

ON-CALL GUIDE
The primary rota changes every Monday at 10:00. Sev1 alerts must be acknowledged within 10 minutes and Sev2 within 30. If the primary hasn't responded after 10 minutes, the secondary is paged. If nobody has responded after 20 minutes in total, the engineering manager is called.
Pay is $400 for a week as primary, plus $75 for each Sev1 call outside working hours. Swaps go in the #oncall channel and are approved by the rota owner, Priya Nair.
### solution
```python
print((16 * 60 + 20) - (14 * 60 + 5))
```
### answer
number 135 exactly

## documents-11
### messy
how much money did the october outage cost us
### data
INCIDENT REVIEW INC-2291
On 14 October 2026 checkout was down from 09:42 to 10:31. The TLS certificate on the payment proxy had expired. 1,840 orders failed. We heard about it from a customer support ticket, not from monitoring.
Actions: alerts 30 days before any certificate expires (owner Tomas Reyes, due 31 October). A runbook for the payment proxy (owner Ada Lindqvist, due 7 November).

---

INCIDENT REVIEW INC-2304
On 3 November 2026 search was slow from 14:05 to 16:20. A database migration had dropped an index. No orders failed. A latency alert caught it.
Action: a checklist for migrations (owner Priya Nair, due 20 November).

---

SUPPLIER SUMMARY: BRIGHTLINE HOSTING
Term: 1 February 2025 to 31 January 2028. Price: $18,400 a month, and yearly increases are capped at 4%. Promised uptime: 99.9% a month. For each full 0.1 percentage points below that, we get 10% of that month's fee back. To leave at the end of the term we must give 120 days' notice.

---

PLANS AND LIMITS
Starter: $29 a month, 3 seats, 100 API requests a minute. Team: $99 a month, 10 seats, 600 API requests a minute. Enterprise: price and limits are agreed with each customer. Monthly plans can be refunded within 14 days. Data can be exported as CSV or JSON. Deleted accounts can be restored for 30 days.
### answer
not stated

## documents-12
### messy
its 2am, sev1, primary isnt answering since 10 min. who gets paged now
### data
ON-CALL GUIDE
The primary rota changes every Monday at 10:00. Sev1 alerts must be acknowledged within 10 minutes and Sev2 within 30. If the primary hasn't responded after 10 minutes, the secondary is paged. If nobody has responded after 20 minutes in total, the engineering manager is called.
Pay is $400 for a week as primary, plus $75 for each Sev1 call outside working hours. Swaps go in the #oncall channel and are approved by the rota owner, Priya Nair.

---

TEAM UPDATE, December 2026
Jonah Weiss left us on 4 December. Mei Tanaka has been release manager since 7 December. From 1 January 2027 Tomas Reyes takes over the on-call rota from Priya Nair. Ada Lindqvist is on leave until 11 January.

---

INCIDENT REVIEW INC-2291
On 14 October 2026 checkout was down from 09:42 to 10:31. The TLS certificate on the payment proxy had expired. 1,840 orders failed. We heard about it from a customer support ticket, not from monitoring.
Actions: alerts 30 days before any certificate expires (owner Tomas Reyes, due 31 October). A runbook for the payment proxy (owner Ada Lindqvist, due 7 November).

---

RELEASE PROCESS
Normal releases go out on Tuesdays and Thursdays. There are no normal releases from 15 December to 4 January, both days included. A hotfix needs approval from the release manager and the on-call lead. Roll back if the error rate stays above 2% for 5 minutes. The release manager is Jonah Weiss.
### answer
text secondary but not engineering manager

## documents-13
### messy
after how many minutes without any answer do they call the engineering manager
### data
RELEASE PROCESS
Normal releases go out on Tuesdays and Thursdays. There are no normal releases from 15 December to 4 January, both days included. A hotfix needs approval from the release manager and the on-call lead. Roll back if the error rate stays above 2% for 5 minutes. The release manager is Jonah Weiss.

---

ON-CALL GUIDE
The primary rota changes every Monday at 10:00. Sev1 alerts must be acknowledged within 10 minutes and Sev2 within 30. If the primary hasn't responded after 10 minutes, the secondary is paged. If nobody has responded after 20 minutes in total, the engineering manager is called.
Pay is $400 for a week as primary, plus $75 for each Sev1 call outside working hours. Swaps go in the #oncall channel and are approved by the rota owner, Priya Nair.

---

INCIDENT REVIEW INC-2304
On 3 November 2026 search was slow from 14:05 to 16:20. A database migration had dropped an index. No orders failed. A latency alert caught it.
Action: a checklist for migrations (owner Priya Nair, due 20 November).

---

TEAM UPDATE, December 2026
Jonah Weiss left us on 4 December. Mei Tanaka has been release manager since 7 December. From 1 January 2027 Tomas Reyes takes over the on-call rota from Priya Nair. Ada Lindqvist is on leave until 11 January.
### answer
number 20 exactly

## documents-14
### messy
I was primary for one week and got 3 sev1 calls in the night, what do i get paid for that in total
### data
ON-CALL GUIDE
The primary rota changes every Monday at 10:00. Sev1 alerts must be acknowledged within 10 minutes and Sev2 within 30. If the primary hasn't responded after 10 minutes, the secondary is paged. If nobody has responded after 20 minutes in total, the engineering manager is called.
Pay is $400 for a week as primary, plus $75 for each Sev1 call outside working hours. Swaps go in the #oncall channel and are approved by the rota owner, Priya Nair.

---

EXPENSES POLICY (March 2026, replaces all earlier versions)
Meals while travelling: up to $65 a day. Hotels: up to $210 a night, or $280 in New York and San Francisco. Keep receipts for anything over $25. Send claims within 30 days of getting back. Flights under 6 hours are economy. A single expense above $500 needs your manager's approval. Above $2,500 it also needs the finance director.

---

LEAVE POLICY
Everyone starts with 20 days of annual leave. You get one extra day for each full year completed after your second, up to 25 days. Up to 5 unused days can be carried into the next year and must be used by 31 March. Sickness longer than 3 days needs a doctor's note. Parental leave is 16 weeks on full pay. Requests for more than 10 working days in a row need 6 weeks' notice.

---

TEAM UPDATE, December 2026
Jonah Weiss left us on 4 December. Mei Tanaka has been release manager since 7 December. From 1 January 2027 Tomas Reyes takes over the on-call rota from Priya Nair. Ada Lindqvist is on leave until 11 January.
### solution
```python
print(400 + 3 * 75)
```
### answer
number 625 exactly

## documents-15
### messy
I want to swap my on call week in february 2027, who approves that
### data
ON-CALL GUIDE
The primary rota changes every Monday at 10:00. Sev1 alerts must be acknowledged within 10 minutes and Sev2 within 30. If the primary hasn't responded after 10 minutes, the secondary is paged. If nobody has responded after 20 minutes in total, the engineering manager is called.
Pay is $400 for a week as primary, plus $75 for each Sev1 call outside working hours. Swaps go in the #oncall channel and are approved by the rota owner, Priya Nair.

---

TEAM UPDATE, December 2026
Jonah Weiss left us on 4 December. Mei Tanaka has been release manager since 7 December. From 1 January 2027 Tomas Reyes takes over the on-call rota from Priya Nair. Ada Lindqvist is on leave until 11 January.

---

RELEASE PROCESS
Normal releases go out on Tuesdays and Thursdays. There are no normal releases from 15 December to 4 January, both days included. A hotfix needs approval from the release manager and the on-call lead. Roll back if the error rate stays above 2% for 5 minutes. The release manager is Jonah Weiss.

---

LEAVE POLICY
Everyone starts with 20 days of annual leave. You get one extra day for each full year completed after your second, up to 25 days. Up to 5 unused days can be carried into the next year and must be used by 31 March. Sickness longer than 3 days needs a doctor's note. Parental leave is 16 weeks on full pay. Requests for more than 10 working days in a row need 6 weeks' notice.
### answer
text tomas reyes | tomas but not priya nair | priya

## documents-16b
### messy
I need a hotfix approved, whats the name of the release manager now? its 10 december 2026 today
### data
RELEASE PROCESS
Normal releases go out on Tuesdays and Thursdays. There are no normal releases from 15 December to 4 January, both days included. A hotfix needs approval from the release manager and the on-call lead. Roll back if the error rate stays above 2% for 5 minutes. The release manager is Jonah Weiss.

---

TEAM UPDATE, December 2026
Jonah Weiss left us on 4 December. Mei Tanaka has been release manager since 7 December. From 1 January 2027 Tomas Reyes takes over the on-call rota from Priya Nair. Ada Lindqvist is on leave until 11 January.

---

ON-CALL GUIDE
The primary rota changes every Monday at 10:00. Sev1 alerts must be acknowledged within 10 minutes and Sev2 within 30. If the primary hasn't responded after 10 minutes, the secondary is paged. If nobody has responded after 20 minutes in total, the engineering manager is called.
Pay is $400 for a week as primary, plus $75 for each Sev1 call outside working hours. Swaps go in the #oncall channel and are approved by the rota owner, Priya Nair.

---

INCIDENT REVIEW INC-2304
On 3 November 2026 search was slow from 14:05 to 16:20. A database migration had dropped an index. No orders failed. A latency alert caught it.
Action: a checklist for migrations (owner Priya Nair, due 20 November).
### answer
text mei tanaka | mei but not jonah weiss | jonah

## documents-17
### messy
ive been here exactly 4 full years, how many vacation days do i get
### data
LEAVE POLICY
Everyone starts with 20 days of annual leave. You get one extra day for each full year completed after your second, up to 25 days. Up to 5 unused days can be carried into the next year and must be used by 31 March. Sickness longer than 3 days needs a doctor's note. Parental leave is 16 weeks on full pay. Requests for more than 10 working days in a row need 6 weeks' notice.

---

From: People team
To: everyone
Date: 18 November 2026
Because of the busy autumn, this year only you can carry over up to 8 unused days instead of 5. They must be used by 30 June 2027. Everything else in the leave policy stays the same.

---

BOOKING TRAVEL
Book everything through Tripdesk. Take the train if the journey is under 4 hours. Book flights at least 14 days ahead. The company pays for visas. Tell your team lead before you book.

---

ON-CALL GUIDE
The primary rota changes every Monday at 10:00. Sev1 alerts must be acknowledged within 10 minutes and Sev2 within 30. If the primary hasn't responded after 10 minutes, the secondary is paged. If nobody has responded after 20 minutes in total, the engineering manager is called.
Pay is $400 for a week as primary, plus $75 for each Sev1 call outside working hours. Swaps go in the #oncall channel and are approved by the rota owner, Priya Nair.
### solution
```python
print(min(25, 20 + max(0, 4 - 2)))
```
### answer
number 22 exactly

## documents-18
### messy
Someone who is here 9 years already, how many days of leave a year
### data
From: People team
To: everyone
Date: 18 November 2026
Because of the busy autumn, this year only you can carry over up to 8 unused days instead of 5. They must be used by 30 June 2027. Everything else in the leave policy stays the same.

---

LEAVE POLICY
Everyone starts with 20 days of annual leave. You get one extra day for each full year completed after your second, up to 25 days. Up to 5 unused days can be carried into the next year and must be used by 31 March. Sickness longer than 3 days needs a doctor's note. Parental leave is 16 weeks on full pay. Requests for more than 10 working days in a row need 6 weeks' notice.

---

TEAM UPDATE, December 2026
Jonah Weiss left us on 4 December. Mei Tanaka has been release manager since 7 December. From 1 January 2027 Tomas Reyes takes over the on-call rota from Priya Nair. Ada Lindqvist is on leave until 11 January.

---

EXPENSES POLICY (March 2026, replaces all earlier versions)
Meals while travelling: up to $65 a day. Hotels: up to $210 a night, or $280 in New York and San Francisco. Keep receipts for anything over $25. Send claims within 30 days of getting back. Flights under 6 hours are economy. A single expense above $500 needs your manager's approval. Above $2,500 it also needs the finance director.
### solution
```python
print(min(25, 20 + max(0, 9 - 2)))
```
### answer
number 25 exactly

## documents-19
### messy
its december 2026, i have 9 days of leave left. how many can i take into next year
### data
LEAVE POLICY
Everyone starts with 20 days of annual leave. You get one extra day for each full year completed after your second, up to 25 days. Up to 5 unused days can be carried into the next year and must be used by 31 March. Sickness longer than 3 days needs a doctor's note. Parental leave is 16 weeks on full pay. Requests for more than 10 working days in a row need 6 weeks' notice.

---

From: People team
To: everyone
Date: 18 November 2026
Because of the busy autumn, this year only you can carry over up to 8 unused days instead of 5. They must be used by 30 June 2027. Everything else in the leave policy stays the same.

---

TEAM UPDATE, December 2026
Jonah Weiss left us on 4 December. Mei Tanaka has been release manager since 7 December. From 1 January 2027 Tomas Reyes takes over the on-call rota from Priya Nair. Ada Lindqvist is on leave until 11 January.

---

BOOKING TRAVEL
Book everything through Tripdesk. Take the train if the journey is under 4 hours. Book flights at least 14 days ahead. The company pays for visas. Tell your team lead before you book.
### answer
number 8 exactly

## documents-20
### messy
until when do i have to use the days i carry over from this year (2026)
### data
LEAVE POLICY
Everyone starts with 20 days of annual leave. You get one extra day for each full year completed after your second, up to 25 days. Up to 5 unused days can be carried into the next year and must be used by 31 March. Sickness longer than 3 days needs a doctor's note. Parental leave is 16 weeks on full pay. Requests for more than 10 working days in a row need 6 weeks' notice.

---

From: People team
To: everyone
Date: 18 November 2026
Because of the busy autumn, this year only you can carry over up to 8 unused days instead of 5. They must be used by 30 June 2027. Everything else in the leave policy stays the same.

---

RELEASE PROCESS
Normal releases go out on Tuesdays and Thursdays. There are no normal releases from 15 December to 4 January, both days included. A hotfix needs approval from the release manager and the on-call lead. Roll back if the error rate stays above 2% for 5 minutes. The release manager is Jonah Weiss.

---

EXPENSES POLICY (March 2026, replaces all earlier versions)
Meals while travelling: up to $65 a day. Hotels: up to $210 a night, or $280 in New York and San Francisco. Keep receipts for anything over $25. Send claims within 30 days of getting back. Flights under 6 hours are economy. A single expense above $500 needs your manager's approval. Above $2,500 it also needs the finance director.
### answer
text june 30 | 30 june | 30th june | 30th of june | 2027 06 30 but not march

## documents-21
### messy
I want to go away for 3 weeks in summer, how many weeks before do I need to ask
### data
LEAVE POLICY
Everyone starts with 20 days of annual leave. You get one extra day for each full year completed after your second, up to 25 days. Up to 5 unused days can be carried into the next year and must be used by 31 March. Sickness longer than 3 days needs a doctor's note. Parental leave is 16 weeks on full pay. Requests for more than 10 working days in a row need 6 weeks' notice.

---

BOOKING TRAVEL
Book everything through Tripdesk. Take the train if the journey is under 4 hours. Book flights at least 14 days ahead. The company pays for visas. Tell your team lead before you book.

---

From: People team
To: everyone
Date: 18 November 2026
Because of the busy autumn, this year only you can carry over up to 8 unused days instead of 5. They must be used by 30 June 2027. Everything else in the leave policy stays the same.

---

RELEASE PROCESS
Normal releases go out on Tuesdays and Thursdays. There are no normal releases from 15 December to 4 January, both days included. A hotfix needs approval from the release manager and the on-call lead. Roll back if the error rate stays above 2% for 5 minutes. The release manager is Jonah Weiss.
### answer
number 6 exactly

## documents-22
### messy
how many weeks parental leave do we have and is it paid? just the weeks
### data
LEAVE POLICY
Everyone starts with 20 days of annual leave. You get one extra day for each full year completed after your second, up to 25 days. Up to 5 unused days can be carried into the next year and must be used by 31 March. Sickness longer than 3 days needs a doctor's note. Parental leave is 16 weeks on full pay. Requests for more than 10 working days in a row need 6 weeks' notice.

---

EXPENSES POLICY (March 2026, replaces all earlier versions)
Meals while travelling: up to $65 a day. Hotels: up to $210 a night, or $280 in New York and San Francisco. Keep receipts for anything over $25. Send claims within 30 days of getting back. Flights under 6 hours are economy. A single expense above $500 needs your manager's approval. Above $2,500 it also needs the finance director.

---

From: People team
To: everyone
Date: 18 November 2026
Because of the busy autumn, this year only you can carry over up to 8 unused days instead of 5. They must be used by 30 June 2027. Everything else in the leave policy stays the same.

---

TEAM UPDATE, December 2026
Jonah Weiss left us on 4 December. Mei Tanaka has been release manager since 7 December. From 1 January 2027 Tomas Reyes takes over the on-call rota from Priya Nair. Ada Lindqvist is on leave until 11 January.
### answer
number 16 exactly

## documents-23
### messy
how many days before the end do we need to tell brightline that we want to leave
### data
SUPPLIER SUMMARY: CORVID ANALYTICS
Term: 1 July 2026 to 30 June 2027, renewing for a year unless either side gives 60 days' notice. Price: $42,000 a year for up to 50 users, then $45 a month for each extra user. Our data is stored in Frankfurt.

---

SUPPLIER SUMMARY: BRIGHTLINE HOSTING
Term: 1 February 2025 to 31 January 2028. Price: $18,400 a month, and yearly increases are capped at 4%. Promised uptime: 99.9% a month. For each full 0.1 percentage points below that, we get 10% of that month's fee back. To leave at the end of the term we must give 120 days' notice.

---

RELEASE PROCESS
Normal releases go out on Tuesdays and Thursdays. There are no normal releases from 15 December to 4 January, both days included. A hotfix needs approval from the release manager and the on-call lead. Roll back if the error rate stays above 2% for 5 minutes. The release manager is Jonah Weiss.

---

SECURITY RULES
Laptops must be encrypted. Passwords need at least 14 characters. Customer data must never be copied into test environments. Report a lost laptop to the security team within 1 hour. Admin tools only work over the VPN. USB storage is not allowed. Contractor accounts are switched off after 90 days unless a manager renews them.
### answer
number 120 exactly

## documents-24
### messy
brightline had 99.7% uptime last month. how many dollars do we get back
### data
SUPPLIER SUMMARY: BRIGHTLINE HOSTING
Term: 1 February 2025 to 31 January 2028. Price: $18,400 a month, and yearly increases are capped at 4%. Promised uptime: 99.9% a month. For each full 0.1 percentage points below that, we get 10% of that month's fee back. To leave at the end of the term we must give 120 days' notice.

---

SUPPLIER SUMMARY: CORVID ANALYTICS
Term: 1 July 2026 to 30 June 2027, renewing for a year unless either side gives 60 days' notice. Price: $42,000 a year for up to 50 users, then $45 a month for each extra user. Our data is stored in Frankfurt.

---

INCIDENT REVIEW INC-2291
On 14 October 2026 checkout was down from 09:42 to 10:31. The TLS certificate on the payment proxy had expired. 1,840 orders failed. We heard about it from a customer support ticket, not from monitoring.
Actions: alerts 30 days before any certificate expires (owner Tomas Reyes, due 31 October). A runbook for the payment proxy (owner Ada Lindqvist, due 7 November).

---

PLANS AND LIMITS
Starter: $29 a month, 3 seats, 100 API requests a minute. Team: $99 a month, 10 seats, 600 API requests a minute. Enterprise: price and limits are agreed with each customer. Monthly plans can be refunded within 14 days. Data can be exported as CSV or JSON. Deleted accounts can be restored for 30 days.
### solution
```python
print(18400 * 0.10 * round((99.9 - 99.7) / 0.1))
```
### answer
number 3680 exactly

## documents-25
### messy
we have 58 people on corvid now. what does that cost us extra per month
### data
SUPPLIER SUMMARY: CORVID ANALYTICS
Term: 1 July 2026 to 30 June 2027, renewing for a year unless either side gives 60 days' notice. Price: $42,000 a year for up to 50 users, then $45 a month for each extra user. Our data is stored in Frankfurt.

---

SUPPLIER SUMMARY: BRIGHTLINE HOSTING
Term: 1 February 2025 to 31 January 2028. Price: $18,400 a month, and yearly increases are capped at 4%. Promised uptime: 99.9% a month. For each full 0.1 percentage points below that, we get 10% of that month's fee back. To leave at the end of the term we must give 120 days' notice.

---

PLANS AND LIMITS
Starter: $29 a month, 3 seats, 100 API requests a minute. Team: $99 a month, 10 seats, 600 API requests a minute. Enterprise: price and limits are agreed with each customer. Monthly plans can be refunded within 14 days. Data can be exported as CSV or JSON. Deleted accounts can be restored for 30 days.

---

EXPENSES POLICY (March 2026, replaces all earlier versions)
Meals while travelling: up to $65 a day. Hotels: up to $210 a night, or $280 in New York and San Francisco. Keep receipts for anything over $25. Send claims within 30 days of getting back. Flights under 6 hours are economy. A single expense above $500 needs your manager's approval. Above $2,500 it also needs the finance director.
### solution
```python
print((58 - 50) * 45)
```
### answer
number 360 exactly

## documents-26
### messy
In which country is brightline hosting our stuff
### data
SUPPLIER SUMMARY: BRIGHTLINE HOSTING
Term: 1 February 2025 to 31 January 2028. Price: $18,400 a month, and yearly increases are capped at 4%. Promised uptime: 99.9% a month. For each full 0.1 percentage points below that, we get 10% of that month's fee back. To leave at the end of the term we must give 120 days' notice.

---

SUPPLIER SUMMARY: CORVID ANALYTICS
Term: 1 July 2026 to 30 June 2027, renewing for a year unless either side gives 60 days' notice. Price: $42,000 a year for up to 50 users, then $45 a month for each extra user. Our data is stored in Frankfurt.

---

SECURITY RULES
Laptops must be encrypted. Passwords need at least 14 characters. Customer data must never be copied into test environments. Report a lost laptop to the security team within 1 hour. Admin tools only work over the VPN. USB storage is not allowed. Contractor accounts are switched off after 90 days unless a manager renews them.

---

INCIDENT REVIEW INC-2291
On 14 October 2026 checkout was down from 09:42 to 10:31. The TLS certificate on the payment proxy had expired. 1,840 orders failed. We heard about it from a customer support ticket, not from monitoring.
Actions: alerts 30 days before any certificate expires (owner Tomas Reyes, due 31 October). A runbook for the payment proxy (owner Ada Lindqvist, due 7 November).
### answer
not stated

## documents-27
### messy
whats the office wifi password
### data
SECURITY RULES
Laptops must be encrypted. Passwords need at least 14 characters. Customer data must never be copied into test environments. Report a lost laptop to the security team within 1 hour. Admin tools only work over the VPN. USB storage is not allowed. Contractor accounts are switched off after 90 days unless a manager renews them.

---

BOOKING TRAVEL
Book everything through Tripdesk. Take the train if the journey is under 4 hours. Book flights at least 14 days ahead. The company pays for visas. Tell your team lead before you book.

---

ON-CALL GUIDE
The primary rota changes every Monday at 10:00. Sev1 alerts must be acknowledged within 10 minutes and Sev2 within 30. If the primary hasn't responded after 10 minutes, the secondary is paged. If nobody has responded after 20 minutes in total, the engineering manager is called.
Pay is $400 for a week as primary, plus $75 for each Sev1 call outside working hours. Swaps go in the #oncall channel and are approved by the rota owner, Priya Nair.

---

PLANS AND LIMITS
Starter: $29 a month, 3 seats, 100 API requests a minute. Team: $99 a month, 10 seats, 600 API requests a minute. Enterprise: price and limits are agreed with each customer. Monthly plans can be refunded within 14 days. Data can be exported as CSV or JSON. Deleted accounts can be restored for 30 days.
### answer
not stated

## documents-28
### messy
how long does the error rate have to be over the limit before we roll back, in minutes
### data
RELEASE PROCESS
Normal releases go out on Tuesdays and Thursdays. There are no normal releases from 15 December to 4 January, both days included. A hotfix needs approval from the release manager and the on-call lead. Roll back if the error rate stays above 2% for 5 minutes. The release manager is Jonah Weiss.

---

ON-CALL GUIDE
The primary rota changes every Monday at 10:00. Sev1 alerts must be acknowledged within 10 minutes and Sev2 within 30. If the primary hasn't responded after 10 minutes, the secondary is paged. If nobody has responded after 20 minutes in total, the engineering manager is called.
Pay is $400 for a week as primary, plus $75 for each Sev1 call outside working hours. Swaps go in the #oncall channel and are approved by the rota owner, Priya Nair.

---

INCIDENT REVIEW INC-2304
On 3 November 2026 search was slow from 14:05 to 16:20. A database migration had dropped an index. No orders failed. A latency alert caught it.
Action: a checklist for migrations (owner Priya Nair, due 20 November).

---

SUPPLIER SUMMARY: BRIGHTLINE HOSTING
Term: 1 February 2025 to 31 January 2028. Price: $18,400 a month, and yearly increases are capped at 4%. Promised uptime: 99.9% a month. For each full 0.1 percentage points below that, we get 10% of that month's fee back. To leave at the end of the term we must give 120 days' notice.
### answer
number 5 exactly

## documents-29
### messy
whats the first day we can do a normal release after christmas? 2026/27
### data
TEAM UPDATE, December 2026
Jonah Weiss left us on 4 December. Mei Tanaka has been release manager since 7 December. From 1 January 2027 Tomas Reyes takes over the on-call rota from Priya Nair. Ada Lindqvist is on leave until 11 January.

---

RELEASE PROCESS
Normal releases go out on Tuesdays and Thursdays. There are no normal releases from 15 December to 4 January, both days included. A hotfix needs approval from the release manager and the on-call lead. Roll back if the error rate stays above 2% for 5 minutes. The release manager is Jonah Weiss.

---

ON-CALL GUIDE
The primary rota changes every Monday at 10:00. Sev1 alerts must be acknowledged within 10 minutes and Sev2 within 30. If the primary hasn't responded after 10 minutes, the secondary is paged. If nobody has responded after 20 minutes in total, the engineering manager is called.
Pay is $400 for a week as primary, plus $75 for each Sev1 call outside working hours. Swaps go in the #oncall channel and are approved by the rota owner, Priya Nair.

---

LEAVE POLICY
Everyone starts with 20 days of annual leave. You get one extra day for each full year completed after your second, up to 25 days. Up to 5 unused days can be carried into the next year and must be used by 31 March. Sickness longer than 3 days needs a doctor's note. Parental leave is 16 weeks on full pay. Requests for more than 10 working days in a row need 6 weeks' notice.
### solution
```python
from datetime import date, timedelta
day = date(2027, 1, 5)
while day.weekday() not in (1, 3): day += timedelta(1)
print(day.strftime('%-d %B'))
```
### answer
text january 5 | 5 january | 5th january | january 5th | 5th of january | 2027 01 05 | jan 5 | 5 jan

## documents-30
### messy
how many api requests per minute does an enterprise customer get
### data
PLANS AND LIMITS
Starter: $29 a month, 3 seats, 100 API requests a minute. Team: $99 a month, 10 seats, 600 API requests a minute. Enterprise: price and limits are agreed with each customer. Monthly plans can be refunded within 14 days. Data can be exported as CSV or JSON. Deleted accounts can be restored for 30 days.

---

SUPPLIER SUMMARY: CORVID ANALYTICS
Term: 1 July 2026 to 30 June 2027, renewing for a year unless either side gives 60 days' notice. Price: $42,000 a year for up to 50 users, then $45 a month for each extra user. Our data is stored in Frankfurt.

---

SUPPLIER SUMMARY: BRIGHTLINE HOSTING
Term: 1 February 2025 to 31 January 2028. Price: $18,400 a month, and yearly increases are capped at 4%. Promised uptime: 99.9% a month. For each full 0.1 percentage points below that, we get 10% of that month's fee back. To leave at the end of the term we must give 120 days' notice.

---

SECURITY RULES
Laptops must be encrypted. Passwords need at least 14 characters. Customer data must never be copied into test environments. Report a lost laptop to the security team within 1 hour. Admin tools only work over the VPN. USB storage is not allowed. Contractor accounts are switched off after 90 days unless a manager renews them.
### answer
not stated
