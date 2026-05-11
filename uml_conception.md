# 📐 Conception du Projet PRONET (UML & Use Cases)

هذا المستند يمثل التصميم الهندسي (Conception) لنظام PRONET باستخدام لغة النمذجة الموحدة (UML). يمكنك استخدام هذه المخططات في مذكرتك أو التوثيق الرسمي للمشروع. 
تم استخدام صيغة `Mermaid` لتوليد الرسوم البيانية.

---

## 1. مخطط حالات الاستخدام (Use Case Diagram)
يوضح هذا المخطط الفاعلين (Actors) في النظام وما هي الوظائف (Use Cases) التي يمكن لكل فاعل القيام بها بناءً على صلاحياته.

```mermaid
usecaseDiagram
    actor "المدير (Admin)" as Admin
    actor "الكاشير (Cashier)" as Cashier
    actor "أمين المخزن (Storekeeper)" as Storekeeper

    usecase "تسجيل الدخول" as UC_Login
    usecase "إجراء عملية بيع (POS)" as UC_POS
    usecase "إدارة العملاء" as UC_Customers
    usecase "إدارة الموردين" as UC_Suppliers
    usecase "إدارة المنتجات والمخزون" as UC_Inventory
    usecase "إجراء المشتريات" as UC_Purchases
    usecase "إدارة الخزينة" as UC_Treasury
    usecase "الاطلاع على الفواتير" as UC_Invoices
    usecase "إدارة المستخدمين" as UC_Users
    usecase "تعديل الإعدادات" as UC_Settings
    usecase "تلقي تقرير نهاية الجلسة" as UC_Email

    Admin --> UC_Login
    Cashier --> UC_Login
    Storekeeper --> UC_Login

    Admin --> UC_Users
    Admin --> UC_Settings
    Admin --> UC_Treasury
    Admin --> UC_Email
    
    Admin --> Cashier : "يمتلك كل صلاحيات"
    Admin --> Storekeeper : "يمتلك كل صلاحيات"

    Cashier --> UC_POS
    Cashier --> UC_Customers
    Cashier --> UC_Invoices

    Storekeeper --> UC_Inventory
    Storekeeper --> UC_Purchases
    Storekeeper --> UC_Suppliers
    Storekeeper --> UC_Invoices
```

---

## 2. مخطط الكيانات والعلاقات / مخطط الفئات (ERD / Class Diagram)
يمثل هذا المخطط هيكلة قاعدة البيانات (Database Schema) والجداول الأساسية وكيفية ارتباطها ببعضها (العلاقات).

```mermaid
erDiagram
    USERS ||--o{ INVOICES : "ينشئ"
    USERS ||--o{ TREASURY : "يسجل"
    CATEGORIES ||--o{ PRODUCTS : "يصنف"
    CUSTOMERS ||--o{ INVOICES : "يشتري (دين)"
    SUPPLIERS ||--o{ INVOICES : "يورّد (دين)"

    USERS {
        int id PK
        string username
        string password_hash
        string full_name
        string email
        string role
        boolean is_active
    }

    CATEGORIES {
        int id PK
        string name
        string description
    }

    PRODUCTS {
        int id PK
        string name
        string barcode
        int category_id FK
        float purchase_price
        float selling_price
        int quantity
        int min_quantity
    }

    CUSTOMERS {
        int id PK
        string name
        string phone
        float balance
    }

    SUPPLIERS {
        int id PK
        string name
        string phone
        float balance
    }

    INVOICES {
        int id PK
        string invoice_number
        string invoice_type "sale/purchase"
        float total_amount
        float discount
        float net_amount
        float paid_amount
        float remaining_amount
        int user_id FK
        int customer_id FK
        int supplier_id FK
    }

    TREASURY {
        int id PK
        string transaction_type "income/expense"
        float amount
        string description
        int user_id FK
    }
```

---

## 3. مخطط النشاط (Activity Diagram): سيناريو عملية البيع (POS Flow)
يوضح هذا المخطط التسلسل المنطقي للعمليات عندما يقوم الكاشير بإجراء عملية بيع لعميل (بما في ذلك الدفع الجزئي والديون).

```mermaid
flowchart TD
    Start([بداية الجلسة]) --> Login[الكاشير يسجل الدخول]
    Login --> OpenPOS[فتح شاشة نقطة البيع POS]
    OpenPOS --> ScanItem{هل مرر الباركود؟}
    
    ScanItem -- نعم --> SearchDB[البحث في قاعدة البيانات]
    ScanItem -- لا --> ManualSearch[بحث يدوي عن المنتج]
    ManualSearch --> SearchDB
    
    SearchDB --> Found{هل المنتج متوفر؟}
    Found -- لا --> ErrorAlert[إشعار خطأ] --> ScanItem
    Found -- نعم --> AddCart[إضافة المنتج للسلة]
    
    AddCart --> CalcTotal[حساب المجموع والضريبة]
    CalcTotal --> MoreItems{إضافة منتج آخر؟}
    MoreItems -- نعم --> ScanItem
    MoreItems -- لا --> Checkout[الضغط على زر الدفع]
    
    Checkout --> SelectCustomer[تحديد العميل]
    SelectCustomer --> InputPayment[إدخال المبلغ المدفوع]
    InputPayment --> CheckDebt{هل المدفوع أقل من الإجمالي؟}
    
    CheckDebt -- نعم --> UpdateCustomer[تحديث رصيد العميل / إضافة دين] --> SaveInvoice
    CheckDebt -- لا --> SaveInvoice[حفظ الفاتورة]
    
    SaveInvoice --> UpdateStock[خصم الكمية من المخزون]
    UpdateStock --> SaveTreasury[تسجيل الدخل في الخزينة]
    SaveTreasury --> PrintPDF[توليد إيصال PDF]
    PrintPDF --> End([انتهاء العملية])
```

---

## 4. مخطط النشاط (Activity Diagram): نهاية الجلسة (Logout Flow)
يوضح ماذا يحدث في الخلفية عند تسجيل الخروج (ميزة الإيميلات التي أضفناها مؤخراً).

```mermaid
flowchart TD
    Start([ضغط زر تسجيل الخروج]) --> DestroyUI[إغلاق واجهة المستخدم]
    DestroyUI --> BackgroundThread[بدء عملية خلفية Async]
    
    BackgroundThread --> FetchSession[جلب وقت بدء الجلسة]
    FetchSession --> FetchData[جلب فواتير ومبيعات المستخدم الحالية]
    FetchData --> HasData{هل توجد عمليات؟}
    
    HasData -- لا --> ClearSession[مسح الجلسة وإظهار شاشة الدخول]
    HasData -- نعم --> FetchAdmins[البحث عن إيميلات المدراء]
    
    FetchAdmins --> HasAdmins{هل يوجد إيميل؟}
    HasAdmins -- لا --> ClearSession
    HasAdmins -- نعم --> BuildHTML[بناء تقرير HTML]
    
    BuildHTML --> SendSMTP[الاتصال بخادم SMTP]
    SendSMTP --> SendMail[إرسال الإيميلات للمدراء]
    SendMail --> ClearSession
```
