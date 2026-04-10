# System Architecture - Before & After Fixes

## 🔴 BEFORE (Problems)

```
┌─────────────────────────────────────────────────────────┐
│                     USER ACTIONS                         │
└─────────────────────────────────────────────────────────┘
                            │
                            ▼
    ┌───────────────────────────────────────────┐
    │   FAQ Creation (Landlord)                 │
    │   ❌ Missing created_by field             │
    │   Result: IntegrityError                  │
    └───────────────────────────────────────────┘
                            │
                            ▼
    ┌───────────────────────────────────────────┐
    │   Report Submission (Tenant)              │
    │   ❌ Non-existent 'title' field           │
    │   Result: AttributeError                  │
    └───────────────────────────────────────────┘
                            │
                            ▼
    ┌───────────────────────────────────────────┐
    │   User Deletion                           │
    │   ❌ CASCADE deletes all reports          │
    │   Result: Data loss + errors              │
    └───────────────────────────────────────────┘
                            │
                            ▼
    ┌───────────────────────────────────────────┐
    │   Reports View                            │
    │   ❌ All reports (pending, ongoing, done) │
    │      mixed together forever               │
    │   Result: Cluttered, no organization      │
    └───────────────────────────────────────────┘
```

---

## 🟢 AFTER (Fixed & Enhanced)

```
┌─────────────────────────────────────────────────────────┐
│                     USER ACTIONS                         │
└─────────────────────────────────────────────────────────┘
                            │
            ┌───────────────┴───────────────┐
            │                               │
            ▼                               ▼
    ┌─────────────┐               ┌─────────────┐
    │  LANDLORD   │               │   TENANT    │
    └──────┬──────┘               └──────┬──────┘
           │                             │
           ▼                             ▼
    
    ┌──────────────────────┐    ┌──────────────────────┐
    │ Create FAQ           │    │ Submit Report        │
    │ ✅ created_by set    │    │ ✅ No 'title' field  │
    │ ✅ Works perfectly   │    │ ✅ Uses only         │
    │                      │    │    problem_desc      │
    └──────────────────────┘    └──────────────────────┘
           │                             │
           │                             │
           ▼                             ▼
    
    ┌──────────────────────────────────────────┐
    │          REPORTS DATABASE                │
    │  ✅ tenant = SET_NULL (not CASCADE)      │
    │  ✅ Reports preserved when user deleted  │
    │  ✅ Shows "Deleted User" in UI          │
    └──────────────────────────────────────────┘
                            │
                            ▼
    ┌─────────────────────────────────────────┐
    │       REPORTS ORGANIZATION               │
    │                                          │
    │  ┌──────────────────────────────────┐  │
    │  │    ACTIVE REPORTS                │  │
    │  │  (is_archived = False)           │  │
    │  │                                  │  │
    │  │  • Pending Reports               │  │
    │  │  • Ongoing Reports               │  │
    │  │  • Completed Reports             │  │
    │  │                                  │  │
    │  │  [Archive Button for Done]       │  │
    │  └──────────────────────────────────┘  │
    │                                          │
    │              │                           │
    │              │ Landlord Archives         │
    │              ▼                           │
    │                                          │
    │  ┌──────────────────────────────────┐  │
    │  │    ARCHIVED REPORTS              │  │
    │  │  (is_archived = True)            │  │
    │  │                                  │  │
    │  │  • Separated from active list    │  │
    │  │  • Filterable by status/date     │  │
    │  │  • Shows statistics              │  │
    │  │  • Can be restored if needed     │  │
    │  │                                  │  │
    │  │  [Restore Button]                │  │
    │  └──────────────────────────────────┘  │
    └─────────────────────────────────────────┘
```

---

## 📊 Data Flow Comparison

### BEFORE - Report Lifecycle:
```
Create → Pending → Ongoing → Done → [Stays in list forever]
                                     ❌ No cleanup
                                     ❌ Cluttered
```

### AFTER - Report Lifecycle:
```
Create → Pending → Ongoing → Done → Archive → [Separate view]
                             ✅      ✅         ✅
                          Clean   Organized  Restorable
```

---

## 🗄️ Database Schema Changes

### reports_report Table:

#### BEFORE:
```sql
CREATE TABLE reports_report (
    id INTEGER PRIMARY KEY,
    tenant_id INTEGER NOT NULL,  -- ❌ NOT NULL
    FOREIGN KEY (tenant_id) 
        REFERENCES accounts_user(id) 
        ON DELETE CASCADE  -- ❌ CASCADE deletes reports
);
```

#### AFTER:
```sql
CREATE TABLE reports_report (
    id INTEGER PRIMARY KEY,
    tenant_id INTEGER NULL,  -- ✅ NULLABLE
    is_archived BOOLEAN DEFAULT FALSE,
    archived_at DATETIME NULL,
    archived_by_id INTEGER NULL,
    FOREIGN KEY (tenant_id) 
        REFERENCES accounts_user(id) 
        ON DELETE SET_NULL,  -- ✅ SET_NULL preserves reports
    FOREIGN KEY (archived_by_id) 
        REFERENCES accounts_user(id) 
        ON DELETE SET_NULL
);
```

---

## 🔄 Archive System Flow

```
┌──────────────────────────────────────────────────────┐
│                  LANDLORD DASHBOARD                   │
└──────────────────────────────────────────────────────┘
                        │
        ┌───────────────┴───────────────┐
        │                               │
        ▼                               ▼
┌───────────────┐              ┌────────────────┐
│ Active Reports│              │ Archived       │
│               │              │ Reports        │
│ • View all    │              │                │
│ • Filter      │              │ • View all     │
│ • Update      │◄────────────►│ • Filter       │
│ • Archive     │   Restore    │ • Restore      │
│               │              │ • Statistics   │
└───────────────┘              └────────────────┘
        │
        │ Archive (status='done')
        ▼
┌─────────────────────┐
│ Confirmation Page   │
│                     │
│ • Show details      │
│ • Confirm/Cancel    │
└──────────┬──────────┘
           │ Confirm
           ▼
┌─────────────────────┐
│ Execute Archive:    │
│ • is_archived=True  │
│ • archived_at=now   │
│ • archived_by=user  │
│ • save()            │
└─────────────────────┘
           │
           ▼
┌─────────────────────┐
│ Report moved to     │
│ archived list       │
│ Success message     │
└─────────────────────┘
```

---

## 🎯 Feature Comparison Table

| Feature | Before | After |
|---------|--------|-------|
| **FAQ Creation** | ❌ Error | ✅ Works |
| **Report Submission** | ❌ Error | ✅ Works |
| **User Deletion** | ❌ Loses reports | ✅ Preserves reports |
| **Reports Organization** | ❌ All mixed | ✅ Active/Archived |
| **Archive System** | ❌ None | ✅ Full system |
| **Restore Reports** | ❌ N/A | ✅ Available |
| **Bulk Operations** | ❌ None | ✅ Bulk archive |
| **Statistics** | ❌ Basic | ✅ Comprehensive |
| **Filters** | ❌ Limited | ✅ Advanced |

---

## 🔐 Security & Permissions

```
┌─────────────────────────────────────────────┐
│              USER ROLES                      │
└─────────────────────────────────────────────┘
                    │
        ┌───────────┴───────────┐
        │                       │
        ▼                       ▼
┌───────────────┐       ┌───────────────┐
│   TENANT      │       │   LANDLORD    │
└───────────────┘       └───────────────┘
        │                       │
        ▼                       ▼
┌───────────────┐       ┌───────────────┐
│ CAN:          │       │ CAN:          │
│ • Create      │       │ • View all    │
│   reports     │       │   reports     │
│ • View own    │       │ • Update      │
│   reports     │       │   reports     │
│ • Counter     │       │ • Set prices  │
│   offer       │       │ • Archive     │
│               │       │ • View archive│
│ CANNOT:       │       │ • Restore     │
│ • View others │       │ • Create FAQs │
│ • Archive     │       │ • Bulk ops    │
│ • Update      │       │               │
└───────────────┘       └───────────────┘
```

---

## 📈 Statistics Dashboard Layout

```
┌────────────────────────────────────────────────────────┐
│              ARCHIVED REPORTS PAGE                      │
└────────────────────────────────────────────────────────┘

┌──────────────┬──────────────┬──────────────┬──────────┐
│ Total: 45    │ Pending: 5   │ Ongoing: 8   │ Done: 32 │
│ [Primary]    │ [Warning]    │ [Info]       │ [Success]│
└──────────────┴──────────────┴──────────────┴──────────┘

┌────────────────────────────────────────────────────────┐
│  FILTERS:                                              │
│  [Status▼]  [Tenant____]  [Room__]  [Date▼]  [Apply]  │
└────────────────────────────────────────────────────────┘

┌────────────────────────────────────────────────────────┐
│ ID │ Tenant    │ Room │ Problem  │ Status │ Actions    │
├────┼───────────┼──────┼──────────┼────────┼────────────┤
│ #1 │ John Doe  │ 101  │ AC broke │ Done   │ [View][↩]  │
│ #2 │ Jane S.   │ 102  │ Lights   │ Done   │ [View][↩]  │
│ #3 │ [Deleted] │ 103  │ Plumbing │ Done   │ [View][↩]  │
└────┴───────────┴──────┴──────────┴────────┴────────────┘
                                            [↩] = Restore
```

---

## 🧪 Testing Flow

```
┌────────────────────────────────────┐
│  START TESTING                     │
└────────────────────────────────────┘
                │
                ▼
┌────────────────────────────────────┐
│  1. Run Migrations                 │
│     python manage.py migrate       │
└────────────────┬───────────────────┘
                │
                ▼
┌────────────────────────────────────┐
│  2. Test FAQ Creation              │
│     Login as landlord → Create FAQ │
│     ✅ Should succeed               │
└────────────────┬───────────────────┘
                │
                ▼
┌────────────────────────────────────┐
│  3. Test Report Submission         │
│     Login as tenant → Create report│
│     ✅ Should succeed               │
└────────────────┬───────────────────┘
                │
                ▼
┌────────────────────────────────────┐
│  4. Test Archive                   │
│     Login as landlord → Archive    │
│     ✅ Report moves to archive      │
└────────────────┬───────────────────┘
                │
                ▼
┌────────────────────────────────────┐
│  5. Test Restore                   │
│     Go to archive → Restore report │
│     ✅ Report back in active list   │
└────────────────┬───────────────────┘
                │
                ▼
┌────────────────────────────────────┐
│  6. Test User Deletion             │
│     Delete tenant → Check reports  │
│     ✅ Reports still exist          │
│     ✅ Shows "Deleted User"         │
└────────────────┬───────────────────┘
                │
                ▼
┌────────────────────────────────────┐
│  ALL TESTS PASSED ✅               │
│  System ready for production       │
└────────────────────────────────────┘
```

---

## 🎨 UI Components Added

### 1. Archive Button (Active Reports)
```html
┌─────────────────────────┐
│ [Archive] ← For done    │
│          reports only   │
└─────────────────────────┘
```

### 2. Restore Button (Archived Reports)
```html
┌─────────────────────────┐
│ [↩ Restore] ← Unarchive │
│             report      │
└─────────────────────────┘
```

### 3. Statistics Cards
```html
┌───────┐ ┌───────┐ ┌───────┐ ┌───────┐
│ Total │ │Pending│ │Ongoing│ │ Done  │
│  45   │ │   5   │ │   8   │ │  32   │
└───────┘ └───────┘ └───────┘ └───────┘
```

### 4. Filters Panel
```html
┌─────────────────────────────────────┐
│ Status: [▼] Tenant: [____]          │
│ Room: [____] Date: [▼] [Apply]      │
└─────────────────────────────────────┘
```

---

**System is now fully functional and organized! 🎉**
