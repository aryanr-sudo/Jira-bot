# JIRA PMO Bot - Indigo Airlines Test Storyline

## 🎯 Test Scenario Overview
**Company**: Indigo Airlines  
**Project**: Digital Transformation Initiative  
**Team**: Product Management & Engineering  
**Goal**: Test all bot features with realistic airline scenarios

---

## 📋 Test Flow Sequence

### **Phase 1: Bot Introduction & Setup** ✈️

#### Test 1.1: Welcome & Help
```
User: hi
Bot: [Welcome message]

User: help
Bot: [Shows all available commands]
```

#### Test 1.2: Connection Test
```
User: test jira
Bot: [Shows JIRA connection status and server info]
```

---

### **Phase 2: AI-Powered Ticket Creation** 🤖

#### Test 2.1: Smart Feature Request (Complex)
```
User: ai create We need to add a real-time flight status notification system for Indigo Airlines passengers. The system should send push notifications to mobile app users when their flight status changes - including delays, gate changes, cancellations, and boarding announcements. It should integrate with our existing flight operations system and support both iOS and Android platforms. We also need an admin dashboard to manage notification templates and view delivery analytics.

Bot: [Analyzes request and shows structured ticket preview with Epic, Story, and Sub-tasks]
Bot: 🎫 Preview:
     📘 Epic: Real-time Flight Notification System
     📋 Story: Implement push notification for flight status updates
     🔧 Dev Sub-tasks:
        - Backend API for notification service
        - Mobile app integration (iOS)
        - Mobile app integration (Android)
        - Admin dashboard for template management
     🧪 QA Sub-tasks:
        - Test notification delivery on iOS
        - Test notification delivery on Android
        - Test admin dashboard functionality
     🚀 DevOps:
        - Setup notification infrastructure and monitoring

User: approve
Bot: [Creates all tickets with links]
     ✅ Epic: IA-101
     ✅ Story: IA-102
     ✅ Dev Sub-tasks: IA-103, IA-104, IA-105, IA-106
     ✅ QA Sub-tasks: IA-107, IA-108, IA-109
     ✅ DevOps: IA-110
```

#### Test 2.2: Smart Feature Request (Medium)
```
User: smart create Add baggage tracking feature where passengers can scan their baggage tag barcode and see real-time location of their checked luggage throughout the journey from check-in to baggage claim

Bot: [Analyzes and shows preview]

User: yes
Bot: [Creates tickets]
```

---

### **Phase 3: Manual Ticket Creation** 📝

#### Test 3.1: Interactive Ticket Creation
```
User: create ticket

Bot: What type of ticket?
     1. Task
     2. Feature
     3. Epic
     4. Subtask

User: 2

Bot: What's the summary/title?

User: Integrate UPI payment gateway for ticket booking

Bot: Provide a description:

User: Enable UPI payment option (Google Pay, PhonePe, Paytm) for domestic flight bookings on web and mobile platforms

Bot: What priority?

User: high

Bot: Assign to someone?

User: dev.team@goindigo.in

Bot: ✅ Ticket Created!
     🎫 IA-120: Integrate UPI payment gateway for ticket booking
```

#### Test 3.2: Quick Create with Skip
```
User: create

Bot: What type?

User: task

Bot: Summary?

User: Update flight search UI with new brand colors

Bot: Description?

User: skip

Bot: Priority?

User: skip

Bot: Assignee?

User: skip

Bot: ✅ Created IA-121
```

---

### **Phase 4: Reading & Searching Tickets** 🔍

#### Test 4.1: Get Ticket Details
```
User: get ticket IA-102

Bot: 🎫 IA-102
     Summary: Implement push notification for flight status updates
     Status: To Do
     Type: Story
     Priority: High
     Assignee: unassigned
     Description: [Full description...]
     🔗 [View in JIRA]
```





#### Test 4.4: Natural Language Query
```
User: what's the status of IA-103?

Bot: 🎫 IA-103
     Summary: Backend API for notification service
     Status: To Do
     ...
```

---

### **Phase 5: Updating Tickets** ✏️

#### Test 5.1: Update Summary
```
User: update IA-120 set summary Integrate UPI and Wallet payments for bookings

Bot: ✅ Updated IA-120 summary
     🔗 [View]
```

#### Test 5.2: Update Description
```
User: update ticket IA-120 set description Enable UPI (Google Pay, PhonePe, Paytm) and digital wallets for domestic and international flight bookings with automatic refund support

Bot: ✅ Updated IA-120 description
```

#### Test 5.3: Update Priority
```
User: update IA-103 set priority Critical

Bot: ✅ Updated IA-103 priority to Critical
```

#### Test 5.4: Add Comment
```
User: add comment to IA-103 Backend team please prioritize this for Sprint 24. We need API endpoints ready by March 15th for mobile integration.

Bot: ✅ Comment added to IA-103
```

#### Test 5.5: Assign Ticket
```
User: assign IA-103 to backend.lead@goindigo.in

Bot: ✅ Assigned IA-103 to backend.lead@goindigo.in
```

#### Test 5.6: Set Priority (Alternative)
```
User: set priority IA-107 High

Bot: ✅ Set IA-107 priority to High
```

---

### **Phase 6: Status Transitions** 🔄

#### Test 6.1: Move to In Progress
```
User: move IA-103 to In Progress

Bot: ✅ Transitioned IA-103 to In Progress
     🔗 [View]
```

#### Test 6.2: Start Working (Alternative)
```
User: start working on IA-104

Bot: ✅ Moved IA-104 to In Progress
```

#### Test 6.3: Mark as Done
```
User: mark IA-107 as done

Bot: ✅ Marked IA-107 as Done
```

#### Test 6.4: General Transition
```
User: transition IA-108 to In Review

Bot: ✅ Transitioned IA-108 to In Review
```

---

### **Phase 7: Natural Language Interactions** 💬

#### Test 7.1: Natural Feature Request Detection
```
User: We need to implement a loyalty program where passengers can earn points on every flight booking and redeem them for discounts or free upgrades

Bot: 🎯 I detected a feature request!
     Would you like me to analyze this and create JIRA tickets?
     
     Reply 'yes' or 'create'

User: yes

Bot: [Analyzes and creates structured tickets]
```

#### Test 7.2: Natural Update Detection
```
User: change the assignee for IA-120 to payments.team@goindigo.in

Bot: 🔄 I detected an update request!
     For best results, use: `assign IA-120 to payments.team@goindigo.in`
```

---

### **Phase 8: Delete Operations** 🗑️

#### Test 8.1: Delete with Confirmation
```
User: delete ticket IA-121

Bot: ⚠️ Are you sure you want to delete IA-121?
     This action cannot be undone.
     
     Reply 'approve' to delete
     Reply 'cancel' to keep

User: approve

Bot: ✅ Deleted IA-121
```

#### Test 8.2: Cancel Deletion
```
User: delete ticket IA-120

Bot: ⚠️ Are you sure?

User: cancel

Bot: ❌ Action cancelled
```

---

### **Phase 9: Error Handling & Edge Cases** ⚠️

#### Test 9.1: Invalid Ticket Key
```
User: get ticket IA-999

Bot: ❌ Ticket IA-999 not found
```

#### Test 9.2: Missing Parameters
```
User: update IA-103

Bot: ❌ Please specify what to update
     Supported updates:
     • update IA-123 set summary...
     • update IA-123 set priority...
```

#### Test 9.3: Invalid Transition
```
User: move IA-103 to Completed

Bot: ❌ Transition not available
     Available transitions: In Progress, Done, Blocked
```

#### Test 9.4: Empty Search
```
User: search

Bot: ❌ Please provide a search term
```

---

### **Phase 10: Complex Real-World Scenarios** 🌟

#### Test 10.1: Multi-Feature Epic Creation
```
User: ai create Indigo Airlines needs a comprehensive check-in system modernization. We need to replace our legacy check-in kiosks with new cloud-based self-service kiosks that support multiple languages (Hindi, English, Tamil, Telugu), handle group bookings, print boarding passes and baggage tags, accept payments for excess baggage, integrate with our biometric verification system, and provide real-time seat selection with dynamic pricing. The system should also have offline mode capability for network outages and sync data when connection is restored.

Bot: [Creates comprehensive Epic with Story and multiple Sub-tasks]

User: approve

Bot: [Creates 15+ tickets organized hierarchically]
```

#### Test 10.2: Sprint Planning Workflow
```
User: search check-in

Bot: [Shows all check-in related tickets]

User: update IA-150 set priority Critical

Bot: ✅ Updated

User: assign IA-150 to kiosk.team@goindigo.in

Bot: ✅ Assigned

User: add comment to IA-150 This is priority for Q1 2024. Bengaluru airport deployment deadline is March 31st.

Bot: ✅ Comment added

User: start working on IA-150

Bot: ✅ Moved to In Progress
```

#### Test 10.3: Bug Reporting
```
User: create ticket

Bot: What type?

User: 1

Bot: Summary?

User: Mobile app crashes when selecting international destinations

Bot: Description?

User: Users report that the Indigo mobile app crashes immediately after tapping on international destination dropdown. Issue occurs on Android 13 and 14. Affects approximately 15% of users based on crash analytics.

Bot: Priority?

User: Critical

Bot: Assignee?

User: mobile.team@goindigo.in

Bot: ✅ Created IA-180: Mobile app crashes when selecting international destinations
```

---

## 📊 Expected Results Summary

### Tickets Created in Test Flow:
- **IA-101**: Epic - Real-time Flight Notification System
- **IA-102**: Story - Implement push notification
- **IA-103-110**: Sub-tasks for notifications (Dev, QA, DevOps)
- **IA-111-119**: Baggage tracking feature tickets
- **IA-120**: UPI payment integration
- **IA-121**: UI update (later deleted)
- **IA-130-145**: Loyalty program tickets
- **IA-150-165**: Check-in system modernization
- **IA-180**: Bug - App crash

### Operations Tested:
✅ AI-powered ticket creation (2 tests)  
✅ Manual ticket creation (2 tests)  
✅ Get ticket details (2 tests)  
✅ Search functionality (2 tests)  
✅ List tickets (1 test)  
✅ Update summary (1 test)  
✅ Update description (1 test)  
✅ Update priority (2 tests)  
✅ Add comments (2 tests)  
✅ Assign tickets (2 tests)  
✅ Status transitions (4 tests)  
✅ Delete operations (2 tests)  
✅ Natural language detection (2 tests)  
✅ Error handling (4 tests)  

---

## 🎬 Quick Start Commands

Copy-paste these to quickly test core features:

```bash
# 1. Welcome
hi

# 2. Test connection
test jira

# 3. AI Create (Complex)
ai create We need a real-time flight status notification system for Indigo Airlines passengers with push notifications for delays, gate changes, and cancellations. Must support iOS and Android with admin dashboard.

# 4. Approve creation
approve

# 5. View created ticket
get ticket IA-102

# 6. Update ticket
update IA-102 set priority Critical

# 7. Start work
start working on IA-102

# 8. Add comment
add comment to IA-102 Mobile team starting development in Sprint 24

# 9. Search
search notification

# 10. List all
list tickets
```

---

## 💡 Testing Tips

1. **Replace Ticket Keys**: If IA-102 doesn't exist, use actual keys from your JIRA
2. **User Emails**: Replace with actual JIRA user emails from your organization
3. **Custom Fields**: Some JIRA instances may have custom required fields
4. **Workflows**: Transition names may differ (To Do, In Progress, Done vs your workflow)
5. **Permissions**: Ensure test user has create/edit/delete permissions

---

## 🚀 Advanced Test Scenarios

### Scenario A: Product Launch Sprint
```
ai create Launch new direct flight route Delhi to Goa with promotional campaign, booking system updates, crew scheduling integration, and customer notification system

approve

search Delhi Goa

assign IA-200 to route.planning@goindigo.in

move IA-201 to In Progress
```

### Scenario B: Incident Response
```
create ticket
Task
Payment gateway down for international bookings
Critical production issue: Customers unable to complete international flight bookings via credit card. Error occurs at payment confirmation step. Revenue impact: ₹50L/hour. Started at 14:30 IST.
Critical
incident.team@goindigo.in
```

### Scenario C: Feature Rollback
```
search biometric verification

get ticket IA-175

add comment to IA-175 Rolling back biometric feature due to 8% failure rate at Mumbai airport. Will re-enable after bug fix in v2.1

move IA-175 to Blocked

update IA-175 set priority High
```

---

## 📈 Success Metrics

After completing this test flow, you should have:
- ✅ 30+ tickets created
- ✅ All CRUD operations tested
- ✅ Natural language understanding verified
- ✅ Error handling validated
- ✅ Complex scenarios executed
- ✅ Workflow transitions confirmed

---

**Ready to test!** Start with Phase 1 and work through each phase sequentially. 🎯