#!/usr/bin/env python3
"""Generate comprehensive ERP System documentation as PDF."""

from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm, cm
from reportlab.lib.colors import HexColor, white, black
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
    PageBreak, ListFlowable, ListItem, KeepTogether
)
from reportlab.lib.enums import TA_LEFT, TA_CENTER, TA_JUSTIFY
from reportlab.platypus.flowables import HRFlowable
import os

OUTPUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "ERP_System_Documentation.pdf")

# Colors
PRIMARY = HexColor("#6366f1")
DARK = HexColor("#1e293b")
GRAY = HexColor("#64748b")
LIGHT_GRAY = HexColor("#f1f5f9")
SUCCESS = HexColor("#10b981")
WARNING = HexColor("#f59e0b")
DANGER = HexColor("#ef4444")

def build_pdf():
    doc = SimpleDocTemplate(
        OUTPUT, pagesize=A4,
        leftMargin=2*cm, rightMargin=2*cm,
        topMargin=2*cm, bottomMargin=2*cm
    )

    styles = getSampleStyleSheet()

    # Custom styles
    styles.add(ParagraphStyle(
        'CoverTitle', parent=styles['Title'],
        fontSize=28, textColor=PRIMARY, spaceAfter=10,
        alignment=TA_CENTER, fontName='Helvetica-Bold'
    ))
    styles.add(ParagraphStyle(
        'CoverSubtitle', parent=styles['Normal'],
        fontSize=14, textColor=GRAY, alignment=TA_CENTER, spaceAfter=6
    ))
    styles.add(ParagraphStyle(
        'H1', parent=styles['Heading1'],
        fontSize=22, textColor=DARK, spaceBefore=20, spaceAfter=12,
        fontName='Helvetica-Bold', borderWidth=0,
        borderPadding=0, borderColor=PRIMARY
    ))
    styles.add(ParagraphStyle(
        'H2', parent=styles['Heading2'],
        fontSize=16, textColor=PRIMARY, spaceBefore=14, spaceAfter=8,
        fontName='Helvetica-Bold'
    ))
    styles.add(ParagraphStyle(
        'H3', parent=styles['Heading3'],
        fontSize=13, textColor=DARK, spaceBefore=10, spaceAfter=6,
        fontName='Helvetica-Bold'
    ))
    styles.add(ParagraphStyle(
        'BodyText2', parent=styles['BodyText'],
        fontSize=10, leading=14, textColor=DARK, alignment=TA_JUSTIFY,
        spaceAfter=6
    ))
    styles.add(ParagraphStyle(
        'BulletText', parent=styles['BodyText'],
        fontSize=10, leading=14, textColor=DARK,
        leftIndent=20, bulletIndent=8, spaceAfter=3
    ))
    styles.add(ParagraphStyle(
        'CodeStyle', parent=styles['Code'],
        fontSize=9, leading=12, backColor=LIGHT_GRAY,
        borderWidth=0.5, borderColor=HexColor("#e2e8f0"),
        borderPadding=6, spaceAfter=8, spaceBefore=4
    ))
    styles.add(ParagraphStyle(
        'TOCEntry', parent=styles['Normal'],
        fontSize=11, leading=16, textColor=PRIMARY,
        leftIndent=10, spaceAfter=4
    ))
    styles.add(ParagraphStyle(
        'TOCSubEntry', parent=styles['Normal'],
        fontSize=10, leading=14, textColor=DARK,
        leftIndent=30, spaceAfter=2
    ))

    story = []

    # ═══════════════════════════════════════════
    # COVER PAGE
    # ═══════════════════════════════════════════
    story.append(Spacer(1, 80))
    story.append(HRFlowable(width="80%", thickness=3, color=PRIMARY, spaceAfter=20))
    story.append(Paragraph("ERP System", styles['CoverTitle']))
    story.append(Paragraph("Complete Technical Documentation", styles['CoverSubtitle']))
    story.append(Spacer(1, 10))
    story.append(HRFlowable(width="80%", thickness=3, color=PRIMARY, spaceBefore=10, spaceAfter=30))
    story.append(Paragraph("Django 5.0 + MySQL + Bootstrap 5", styles['CoverSubtitle']))
    story.append(Paragraph("Version 1.0", styles['CoverSubtitle']))
    story.append(Spacer(1, 40))
    story.append(Paragraph("Stewart Milton", styles['CoverSubtitle']))
    story.append(Paragraph("2026", styles['CoverSubtitle']))
    story.append(PageBreak())

    # ═══════════════════════════════════════════
    # TABLE OF CONTENTS
    # ═══════════════════════════════════════════
    story.append(Paragraph("Table of Contents", styles['H1']))
    story.append(HRFlowable(width="100%", thickness=1, color=PRIMARY, spaceAfter=15))
    toc_items = [
        ("1.", "System Overview"),
        ("2.", "Technology Stack"),
        ("3.", "Project Structure"),
        ("4.", "Database Architecture"),
        ("5.", "Application Modules"),
        ("", "5.1  Core App"),
        ("", "5.2  Authentication App"),
        ("", "5.3  Inventory App"),
        ("", "5.4  Sales App"),
        ("", "5.5  Credits App"),
        ("", "5.6  Accounting App"),
        ("", "5.7  Analytics App"),
        ("6.", "Services Layer"),
        ("7.", "Authentication & RBAC"),
        ("8.", "UI Design System"),
        ("9.", "Management Commands"),
        ("10.", "URL Routes"),
        ("11.", "Testing"),
        ("12.", "Deployment"),
    ]
    for num, title in toc_items:
        if num:
            story.append(Paragraph(f"<b>{num}</b>  {title}", styles['TOCEntry']))
        else:
            story.append(Paragraph(title, styles['TOCSubEntry']))
    story.append(PageBreak())

    # ═══════════════════════════════════════════
    # 1. SYSTEM OVERVIEW
    # ═══════════════════════════════════════════
    story.append(Paragraph("1. System Overview", styles['H1']))
    story.append(HRFlowable(width="100%", thickness=1, color=PRIMARY, spaceAfter=12))
    story.append(Paragraph(
        "This is a full-featured Enterprise Resource Planning (ERP) system built with Django and MySQL. "
        "It provides end-to-end business management including inventory tracking, sales/invoicing, "
        "credit management, double-entry accounting, and analytics reporting. "
        "The system uses a premium Bootstrap 5 UI with dark/light mode support and is designed for "
        "multi-warehouse, multi-user operations with role-based access control.",
        styles['BodyText2']
    ))
    story.append(Spacer(1, 8))
    story.append(Paragraph("<b>Key Capabilities:</b>", styles['BodyText2']))
    bullets = [
        "Inventory management with FIFO batch tracking and stock movements",
        "Sales invoicing (cash & credit) with POS terminal sessions",
        "Credit account management with limit enforcement and aging reports",
        "Double-entry bookkeeping with automatic journal posting",
        "Business analytics: P&L, top products, inventory turnover, sales by warehouse",
        "Role-based access control (6 roles) with full audit trail",
        "Premium responsive UI with dark/light mode",
        "Currency: TSh (Tanzanian Shilling)",
    ]
    for b in bullets:
        story.append(Paragraph(f"<bullet>&bull;</bullet> {b}", styles['BulletText']))
    story.append(PageBreak())

    # ═══════════════════════════════════════════
    # 2. TECHNOLOGY STACK
    # ═══════════════════════════════════════════
    story.append(Paragraph("2. Technology Stack", styles['H1']))
    story.append(HRFlowable(width="100%", thickness=1, color=PRIMARY, spaceAfter=12))
    stack_data = [
        ["Component", "Technology", "Version"],
        ["Backend", "Django (Python)", "5.0.14"],
        ["Database", "MySQL (MariaDB)", "12.3.2"],
        ["Frontend", "Bootstrap 5 + Bootstrap Icons", "5.3.3 / 1.11.3"],
        ["CSS", "Custom CSS (erp-* design system)", "Custom"],
        ["Fonts", "Inter (Google Fonts)", "-"],
        ["WSGI Server", "Gunicorn", "21.2+"],
        ["Static Files", "WhiteNoise", "6.5+"],
        ["Image Handling", "Pillow", "10.2+"],
        ["PDF Generation", "ReportLab", "4.1+"],
        ["Error Tracking", "Sentry SDK", "1.35+"],
        ["CORS", "django-cors-headers", "4.3+"],
        ["File Cleanup", "django-cleanup", "8.0+"],
        ["Config", "python-decouple", "3.8+"],
        ["Cache", "LocMemCache", "Django built-in"],
    ]
    t = Table(stack_data, colWidths=[4*cm, 7*cm, 4*cm])
    t.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), PRIMARY),
        ('TEXTCOLOR', (0, 0), (-1, 0), white),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 9),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('GRID', (0, 0), (-1, -1), 0.5, HexColor("#e2e8f0")),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [white, LIGHT_GRAY]),
        ('TOPPADDING', (0, 0), (-1, -1), 6),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
        ('LEFTPADDING', (0, 0), (-1, -1), 8),
    ]))
    story.append(t)
    story.append(PageBreak())

    # ═══════════════════════════════════════════
    # 3. PROJECT STRUCTURE
    # ═══════════════════════════════════════════
    story.append(Paragraph("3. Project Structure", styles['H1']))
    story.append(HRFlowable(width="100%", thickness=1, color=PRIMARY, spaceAfter=12))
    story.append(Paragraph(
        "The project follows Django best practices with a modular app structure, "
        "separate settings per environment, and a services layer for business logic.",
        styles['BodyText2']
    ))
    structure_text = """<b>my_erp_project/</b>
├── <b>config/</b>                    # Project configuration
│   ├── settings/              # base.py, local.py, production.py
│   ├── urls.py                # Root URL configuration
│   ├── asgi.py / wsgi.py      # ASGI/WSGI entry points
├── <b>apps/</b>                     # Django applications (7 apps)
│   ├── core/                  # Base models, audit logs, dashboard
│   ├── authentication/        # Custom user model, login, RBAC
│   ├── inventory/             # Products, warehouses, stock
│   ├── sales/                 # Customers, invoices, POS
│   ├── credits/               # Credit accounts, settlements
│   ├── accounting/            # Chart of accounts, journals
│   └── analytics/             # Reports, P&L, KPIs
├── <b>services/</b>                  # Shared services layer
│   ├── reporting/             # Report generation service
│   ├── documents/             # Document generation (placeholder)
│   └── reconciliation/        # Financial reconciliation (placeholder)
├── <b>templates/</b>                 # 45+ HTML templates
│   ├── base/                  # Base template with sidebar
│   ├── core/                  # Dashboard
│   ├── auth/                  # Login, users
│   ├── inventory/             # Products, stock, warehouses
│   ├── sales/                 # Invoices, customers, POS
│   ├── credits/               # Credit management
│   ├── accounting/            # Accounts, journals, trial balance
│   ├── analytics/             # Analytics dashboards
│   └── reports/               # Report generation
├── <b>static/</b>                    # Static files
│   └── css/style.css          # Premium CSS design system (450+ lines)
├── <b>tests/</b>                     # Test suite (6 test files)
├── manage.py                  # Django management script
├── requirements.txt           # Python dependencies
└── gunicorn.conf.py           # Gunicorn configuration"""
    story.append(Paragraph(structure_text.replace('\n', '<br/>'), styles['CodeStyle']))
    story.append(PageBreak())

    # ═══════════════════════════════════════════
    # 4. DATABASE ARCHITECTURE
    # ═══════════════════════════════════════════
    story.append(Paragraph("4. Database Architecture", styles['H1']))
    story.append(HRFlowable(width="100%", thickness=1, color=PRIMARY, spaceAfter=12))
    story.append(Paragraph(
        "The system uses MySQL (MariaDB) in production with 21 concrete models across 7 apps. "
        "All domain models inherit from BaseModel which provides UUID primary keys, "
        "created/updated timestamps, and soft-delete support.",
        styles['BodyText2']
    ))

    # Abstract models
    story.append(Paragraph("4.1 Abstract Base Models", styles['H2']))
    abstract_data = [
        ["Model", "Purpose", "Key Fields"],
        ["TimeStampedModel", "Audit timestamps", "created_at, updated_at"],
        ["SoftDeleteModel", "Soft-delete pattern", "is_deleted, deleted_at"],
        ["UUIDModel", "UUID primary keys", "id (UUID, PK)"],
        ["BaseModel", "Combined base for all models", "All above fields"],
    ]
    t = Table(abstract_data, colWidths=[3.5*cm, 4*cm, 8*cm])
    t.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), PRIMARY),
        ('TEXTCOLOR', (0, 0), (-1, 0), white),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 9),
        ('GRID', (0, 0), (-1, -1), 0.5, HexColor("#e2e8f0")),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [white, LIGHT_GRAY]),
        ('TOPPADDING', (0, 0), (-1, -1), 5),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 5),
        ('LEFTPADDING', (0, 0), (-1, -1), 6),
    ]))
    story.append(t)
    story.append(Spacer(1, 10))

    # All models
    story.append(Paragraph("4.2 Complete Model Reference", styles['H2']))
    models_data = [
        ["#", "Model", "App", "Key Fields"],
        ["1", "AuditLog", "core", "actor, action, model_name, changes, ip_address"],
        ["2", "User", "auth", "role, phone, branch, is_active_employee"],
        ["3", "Role", "auth", "name, description, permissions (JSON)"],
        ["4", "UserRoleAssignment", "auth", "user, role, assigned_by"],
        ["5", "Account", "accounting", "code, name, account_type, parent, is_system_account"],
        ["6", "JournalEntry", "accounting", "entry_number, date, description, status, posted_by"],
        ["7", "JournalItem", "accounting", "entry, account, debit, credit"],
        ["8", "ProductCategory", "inventory", "name, parent"],
        ["9", "Product", "inventory", "sku, barcode, name, unit_price, cost_price, tax_rate"],
        ["10", "Warehouse", "inventory", "code, name, manager"],
        ["11", "StockLevel", "inventory", "product, warehouse, quantity"],
        ["12", "StockBatch", "inventory", "product, warehouse, batch_number, unit_cost, expiry_date"],
        ["13", "StockMovement", "inventory", "product, warehouse, movement_type, quantity, batch"],
        ["14", "Customer", "sales", "first_name, last_name, email, phone, address"],
        ["15", "PaymentMode", "sales", "name, code"],
        ["16", "POSTerminalSession", "sales", "terminal_id, cashier, warehouse, status"],
        ["17", "Invoice", "sales", "invoice_number, customer, warehouse, status, grand_total"],
        ["18", "InvoiceItem", "sales", "invoice, product, quantity, unit_price, cost_price_at_sale"],
        ["19", "CustomerCreditAccount", "credits", "customer, credit_limit, outstanding_balance"],
        ["20", "CreditTransaction", "credits", "credit_account, transaction_type, amount"],
        ["21", "ReportCache", "analytics", "report_type, data (JSON), expires_at"],
    ]
    t = Table(models_data, colWidths=[0.8*cm, 3.8*cm, 2.5*cm, 8.5*cm])
    t.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), PRIMARY),
        ('TEXTCOLOR', (0, 0), (-1, 0), white),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 8),
        ('GRID', (0, 0), (-1, -1), 0.5, HexColor("#e2e8f0")),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [white, LIGHT_GRAY]),
        ('TOPPADDING', (0, 0), (-1, -1), 4),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
        ('LEFTPADDING', (0, 0), (-1, -1), 4),
    ]))
    story.append(t)
    story.append(PageBreak())

    # ═══════════════════════════════════════════
    # 5. APPLICATION MODULES
    # ═══════════════════════════════════════════
    story.append(Paragraph("5. Application Modules", styles['H1']))
    story.append(HRFlowable(width="100%", thickness=1, color=PRIMARY, spaceAfter=12))

    # 5.1 Core
    story.append(Paragraph("5.1 Core App (apps.core)", styles['H2']))
    story.append(Paragraph(
        "The foundation layer providing abstract base models, audit logging, mixins, managers, "
        "and the main dashboard view. All domain models inherit from BaseModel defined here.",
        styles['BodyText2']
    ))
    story.append(Paragraph("<b>Views:</b>", styles['BodyText2']))
    story.append(Paragraph("<bullet>&bull;</bullet> <b>DashboardView</b> - Main dashboard with today's sales, monthly sales, low stock count, receivables, overdue invoices, and recent activity", styles['BulletText']))
    story.append(Paragraph("<bullet>&bull;</bullet> <b>ActivityLogView</b> - Paginated audit log viewer", styles['BulletText']))
    story.append(Paragraph("<b>Key Features:</b>", styles['BodyText2']))
    story.append(Paragraph("<bullet>&bull;</bullet> <b>AuditLog</b> model: Immutable audit trail with actor, action, state changes, IP address, user agent, and business reason", styles['BulletText']))
    story.append(Paragraph("<bullet>&bull;</bullet> <b>AuditMixin</b>: Provides log_audit() method for any model", styles['BulletText']))
    story.append(Paragraph("<bullet>&bull;</bullet> <b>Managers</b>: SoftDeleteManager (filters deleted), AllObjectsManager (includes deleted)", styles['BulletText']))
    story.append(Paragraph("<bullet>&bull;</bullet> <b>Mixins</b>: ERPLoginRequiredMixin, RoleRequiredMixin, PaginationMixin, SuccessMessageMixin", styles['BulletText']))

    # 5.2 Authentication
    story.append(Paragraph("5.2 Authentication App (apps.authentication)", styles['H2']))
    story.append(Paragraph(
        "Custom User model extending AbstractUser with role-based access control. "
        "6 user roles: ADMIN, CASHIER, INVENTORY_OP, CREDIT_OFFICER, ACCOUNTANT, MANAGER.",
        styles['BodyText2']
    ))
    story.append(Paragraph("<b>Views:</b>", styles['BodyText2']))
    auth_views = [
        ("LoginView", "POST-based login with IP tracking and AuditLog entry"),
        ("LogoutView", "Creates LOGOUT audit entry, logs out user"),
        ("UserListView", "Paginated user list (ADMIN/MANAGER only)"),
        ("UserCreateView", "Create new users (ADMIN only)"),
        ("UserUpdateView", "Edit user details (ADMIN only)"),
        ("ProfileView", "Display current user profile"),
    ]
    for name, desc in auth_views:
        story.append(Paragraph(f"<bullet>&bull;</bullet> <b>{name}</b> - {desc}", styles['BulletText']))
    story.append(Paragraph("<b>Permission Model:</b> Dictionary-based with role-specific permission lists. "
                           "ADMIN has ['all'], other roles have granular access.", styles['BodyText2']))

    # 5.3 Inventory
    story.append(Paragraph("5.3 Inventory App (apps.inventory)", styles['H2']))
    story.append(Paragraph(
        "Complete inventory management with product catalog, warehouse tracking, "
        "FIFO batch-based stock deduction, stock movements, and low-stock alerts.",
        styles['BodyText2']
    ))
    story.append(Paragraph("<b>Models:</b> Product, ProductCategory (hierarchical), Warehouse, StockLevel, StockBatch, StockMovement", styles['BodyText2']))
    story.append(Paragraph("<b>Views:</b>", styles['BodyText2']))
    inv_views = [
        "ProductListView - Searchable/filterable product list",
        "ProductCreateView / ProductUpdateView - Product CRUD",
        "ProductDetailView - Product detail with stock levels",
        "WarehouseListView / WarehouseCreateView - Warehouse management",
        "StockLevelListView - Current stock by warehouse",
        "ReceiveStockView - Stock receipt with batch tracking",
        "AdjustStockView - Manual adjustment with business reason",
        "StockMovementListView - Movement history with filters",
        "LowStockAlertView - Products below reorder threshold",
        "CategoryListView / CategoryCreateView - Product categories",
    ]
    for v in inv_views:
        story.append(Paragraph(f"<bullet>&bull;</bullet> {v}", styles['BulletText']))

    # 5.4 Sales
    story.append(Paragraph("5.4 Sales App (apps.sales)", styles['H2']))
    story.append(Paragraph(
        "Customer management, sales invoicing (cash & credit), POS terminal session tracking, "
        "and payment recording. Features dynamic invoice form with JavaScript line item management.",
        styles['BodyText2']
    ))
    story.append(Paragraph("<b>Models:</b> Customer, PaymentMode, POSTerminalSession, Invoice, InvoiceItem", styles['BodyText2']))
    story.append(Paragraph("<b>Views:</b>", styles['BodyText2']))
    sales_views = [
        "CustomerListView / CustomerCreateView / CustomerDetailView - Customer CRUD",
        "InvoiceListView - Invoice list with status filter",
        "InvoiceCreateView - Dynamic invoice form (JS line items, JSON serialization)",
        "InvoiceDetailView - Invoice detail with items, payment/void forms",
        "InvoicePaymentView - Record partial/full payment",
        "InvoiceVoidView - Non-destructive void with reason",
        "TerminalSessionListView / TerminalOpenView / TerminalCloseView - POS sessions",
    ]
    for v in sales_views:
        story.append(Paragraph(f"<bullet>&bull;</bullet> {v}", styles['BulletText']))

    # 5.5 Credits
    story.append(Paragraph("5.5 Credits App (apps.credits)", styles['H2']))
    story.append(Paragraph(
        "Credit account management with limit enforcement, transaction history, "
        "settlements, lock/unlock, write-offs, and AR aging reports.",
        styles['BodyText2']
    ))
    story.append(Paragraph("<b>Models:</b> CustomerCreditAccount (OneToOne with Customer), CreditTransaction (append-only ledger)", styles['BodyText2']))
    story.append(Paragraph("<b>Views:</b>", styles['BodyText2']))
    credit_views = [
        "CreditAccountListView - Credit accounts with search",
        "CreditAccountDetailView - Account detail with transaction history",
        "CreditAccountCreateView - Open new credit account",
        "CreditSettlementView - Record settlement (atomic, capped at balance)",
        "CreditLockView / CreditUnlockView - Account lock management",
        "AgingReportView - AR aging with buckets (current/30/60/90/90+)",
    ]
    for v in credit_views:
        story.append(Paragraph(f"<bullet>&bull;</bullet> {v}", styles['BulletText']))

    # 5.6 Accounting
    story.append(Paragraph("5.6 Accounting App (apps.accounting)", styles['H2']))
    story.append(Paragraph(
        "Double-entry bookkeeping with hierarchical chart of accounts, "
        "journal entries with automatic balancing, and trial balance report.",
        styles['BodyText2']
    ))
    story.append(Paragraph("<b>Models:</b> Account (hierarchical), JournalEntry, JournalItem", styles['BodyText2']))
    story.append(Paragraph("<b>Views:</b>", styles['BodyText2']))
    acct_views = [
        "AccountListView - Chart of accounts (paginated 50)",
        "AccountCreateView / AccountUpdateView - Account CRUD",
        "JournalEntryListView - Journal entries with status/date filters",
        "JournalEntryCreateView - Dynamic form (JS lines, live balance display)",
        "JournalEntryDetailView - Journal entry with items and totals",
        "TrialBalanceView - Trial balance as of date",
    ]
    for v in acct_views:
        story.append(Paragraph(f"<bullet>&bull;</bullet> {v}", styles['BulletText']))

    # 5.7 Analytics
    story.append(Paragraph("5.7 Analytics App (apps.analytics)", styles['H2']))
    story.append(Paragraph(
        "Business intelligence with revenue analysis, profit & loss, top products, "
        "inventory turnover, and sales breakdowns by warehouse/payment type.",
        styles['BodyText2']
    ))
    story.append(Paragraph("<b>Views:</b>", styles['BodyText2']))
    analytics_views = [
        "AnalyticsDashboardView - Today/month/year KPIs, top products, daily trends",
        "PnLReportView - Date-range P&L with daily trend",
        "TopProductsView - Top 25 products with COGS and margin",
        "InventoryTurnoverView - Turnover ratio analysis",
        "SalesByWarehouseView - Revenue by warehouse and payment type",
    ]
    for v in analytics_views:
        story.append(Paragraph(f"<bullet>&bull;</bullet> {v}", styles['BulletText']))
    story.append(PageBreak())

    # ═══════════════════════════════════════════
    # 6. SERVICES LAYER
    # ═══════════════════════════════════════════
    story.append(Paragraph("6. Services Layer", styles['H1']))
    story.append(HRFlowable(width="100%", thickness=1, color=PRIMARY, spaceAfter=12))
    story.append(Paragraph(
        "Business logic is separated into services (write operations) and selectors (read-only queries). "
        "All services use @transaction.atomic for data integrity.",
        styles['BodyText2']
    ))

    story.append(Paragraph("6.1 Inventory Services", styles['H2']))
    inv_svc = [
        ("receive_stock()", "Receives stock with batch tracking, row-level locking, creates RECEIPT movement"),
        ("adjust_stock()", "Manual adjustment with mandatory business reason"),
        ("deduct_stock_for_sale()", "Atomic FIFO deduction with row-level locking, validates sufficient stock"),
        ("transfer_stock()", "Inter-warehouse transfer, locks both source and destination"),
        ("get_product_stock()", "Returns current stock total for product at warehouse"),
    ]
    for name, desc in inv_svc:
        story.append(Paragraph(f"<bullet>&bull;</bullet> <b>{name}</b> - {desc}", styles['BulletText']))

    story.append(Paragraph("6.2 Sales Services", styles['H2']))
    sales_svc = [
        ("generate_invoice_number()", "Format: INV-YYYYMMDD-NNNN (sequential daily)"),
        ("open_terminal_session()", "Creates POS session, validates no existing open session"),
        ("close_terminal_session()", "Closes session, calculates expected balance and discrepancy"),
        ("post_cash_sale()", "ATOMIC: Creates invoice, validates/locks stock, deducts FIFO, posts journal"),
        ("post_credit_sale()", "Wraps post_cash_sale(), validates credit limit, posts credit transaction"),
        ("record_payment()", "Records payment, posts journal (Cash debit, Receivable credit)"),
        ("void_invoice()", "Non-destructive void with reason, AuditLog entry"),
    ]
    for name, desc in sales_svc:
        story.append(Paragraph(f"<bullet>&bull;</bullet> <b>{name}</b> - {desc}", styles['BulletText']))

    story.append(Paragraph("6.3 Credit Services", styles['H2']))
    credit_svc = [
        ("open_credit_account()", "Creates credit account, validates no existing active account"),
        ("validate_credit_limit()", "Checks existence, lock status, projected balance within limit"),
        ("post_credit_transaction()", "Posts credit transaction with optional journal entry"),
        ("settle_customer_account()", "Atomic settlement, capped at outstanding balance"),
        ("write_off()", "Bad debt write-off with journal posting"),
        ("lock/unlock_credit_account()", "Account lock management"),
    ]
    for name, desc in credit_svc:
        story.append(Paragraph(f"<bullet>&bull;</bullet> <b>{name}</b> - {desc}", styles['BulletText']))

    story.append(Paragraph("6.4 Accounting Services", styles['H2']))
    acct_svc = [
        ("generate_entry_number()", "Format: JE-YYYYMMDD-NNNN"),
        ("post_journal_entry()", "ATOMIC: Creates entry + items, validates balance, marks POSTED"),
        ("reverse_journal_entry()", "Creates reversing entry (swaps all debits/credits)"),
        ("get_account_balance()", "Calculates net balance based on account type rules"),
    ]
    for name, desc in acct_svc:
        story.append(Paragraph(f"<bullet>&bull;</bullet> <b>{name}</b> - {desc}", styles['BulletText']))

    story.append(Paragraph("6.5 Analytics Selectors (Read-Only)", styles['H2']))
    analytics_sel = [
        "revenue_for_period() - Revenue, tax, discount, invoice count for PAID invoices",
        "cogs_for_period() - COGS as quantity x cost_price_at_sale",
        "gross_profit_for_period() - Revenue - COGS, margin percentage",
        "daily_sales_trend() - Daily revenue and count",
        "monthly_revenue_trend() - Monthly revenue",
        "top_selling_products() - Top products by revenue",
        "inventory_turnover() - Turnover ratio = COGS / average inventory",
        "profit_and_loss() - Full P&L report",
        "sales_by_warehouse() / sales_by_payment_type() - Breakdowns",
    ]
    for s in analytics_sel:
        story.append(Paragraph(f"<bullet>&bull;</bullet> {s}", styles['BulletText']))

    story.append(Paragraph("6.6 Shared Reporting Service", styles['H2']))
    story.append(Paragraph(
        "Located in services/reporting/, generates P&L, Inventory Valuation, and Customer Statement "
        "reports. Stores results in ReportCache with TTL-based expiry.",
        styles['BodyText2']
    ))
    story.append(PageBreak())

    # ═══════════════════════════════════════════
    # 7. AUTHENTICATION & RBAC
    # ═══════════════════════════════════════════
    story.append(Paragraph("7. Authentication & RBAC", styles['H1']))
    story.append(HRFlowable(width="100%", thickness=1, color=PRIMARY, spaceAfter=12))

    story.append(Paragraph("7.1 Authentication Flow", styles['H2']))
    story.append(Paragraph(
        "1. User visits / - root_redirect checks authentication<br/>"
        "2. If not authenticated, redirects to /login/<br/>"
        "3. Login form collects username + password<br/>"
        "4. LoginView calls Django authenticate(), then login()<br/>"
        "5. Saves last_login_ip, creates AuditLog LOGIN entry<br/>"
        "6. Redirects to core:dashboard<br/>"
        "7. Logout creates AuditLog LOGOUT entry, redirects to auth:login",
        styles['BodyText2']
    ))

    story.append(Paragraph("7.2 Role-Based Access Control", styles['H2']))
    rbac_data = [
        ["Role", "Permissions"],
        ["ADMIN", "All operations (bypasses all checks)"],
        ["MANAGER", "Sales (view/create/void), Inventory (view/receive/adjust), Credits (view/approve/settle), Accounting (view), Reports (view)"],
        ["CASHIER", "Sales (view/create), Inventory (view)"],
        ["INVENTORY_OP", "Inventory (view/receive/adjust/transfer)"],
        ["CREDIT_OFFICER", "Credits (view/approve/settle)"],
        ["ACCOUNTANT", "Accounting (view/post/journal), Reports (view)"],
    ]
    t = Table(rbac_data, colWidths=[3*cm, 12.5*cm])
    t.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), PRIMARY),
        ('TEXTCOLOR', (0, 0), (-1, 0), white),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 9),
        ('GRID', (0, 0), (-1, -1), 0.5, HexColor("#e2e8f0")),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [white, LIGHT_GRAY]),
        ('TOPPADDING', (0, 0), (-1, -1), 5),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 5),
        ('LEFTPADDING', (0, 0), (-1, -1), 6),
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
    ]))
    story.append(t)
    story.append(Spacer(1, 10))
    story.append(Paragraph(
        "Access is enforced via <b>RoleRequiredMixin</b> on each view class. "
        "Each view declares a required_roles list. Superusers bypass all role checks.",
        styles['BodyText2']
    ))
    story.append(PageBreak())

    # ═══════════════════════════════════════════
    # 8. UI DESIGN SYSTEM
    # ═══════════════════════════════════════════
    story.append(Paragraph("8. UI Design System", styles['H1']))
    story.append(HRFlowable(width="100%", thickness=1, color=PRIMARY, spaceAfter=12))
    story.append(Paragraph(
        "Premium Bootstrap 5 UI with custom CSS design system (450+ lines). "
        "Features dark/light mode with localStorage persistence. "
        "All templates use erp-* CSS class prefix for consistent styling.",
        styles['BodyText2']
    ))

    story.append(Paragraph("8.1 Design Tokens", styles['H2']))
    tokens_data = [
        ["Token", "Value", "Usage"],
        ["Primary", "#6366f1 (Indigo)", "Buttons, links, active states"],
        ["Success", "#10b981", "Positive values, success badges"],
        ["Warning", "#f59e0b", "Pending states, warnings"],
        ["Danger", "#ef4444", "Errors, deletions, critical"],
        ["Info", "#06b6d4", "Informational elements"],
        ["Border Radius", "12px (cards), 8px (small)", "Consistent rounded corners"],
        ["Shadows", "4 levels (sm to xl)", "Depth and elevation"],
        ["Font", "Inter (Google Fonts)", "Primary typography"],
    ]
    t = Table(tokens_data, colWidths=[3*cm, 5*cm, 7.5*cm])
    t.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), PRIMARY),
        ('TEXTCOLOR', (0, 0), (-1, 0), white),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 9),
        ('GRID', (0, 0), (-1, -1), 0.5, HexColor("#e2e8f0")),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [white, LIGHT_GRAY]),
        ('TOPPADDING', (0, 0), (-1, -1), 5),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 5),
        ('LEFTPADDING', (0, 0), (-1, -1), 6),
    ]))
    story.append(t)
    story.append(Spacer(1, 10))

    story.append(Paragraph("8.2 Component Library", styles['H2']))
    components = [
        (".erp-sidebar", "Fixed left sidebar (260px), responsive overlay on mobile"),
        (".erp-topbar", "Sticky top bar with backdrop blur"),
        (".erp-card / erp-card-header", "Card component with header/body sections"),
        (".erp-stat-card", "Dashboard KPI card with icon/value/label"),
        (".erp-table", "Styled data tables with hover effects"),
        (".erp-btn-*", "Button system: primary, success, danger, outline, sm, lg"),
        (".erp-form-control", "Styled form inputs"),
        (".erp-badge-*", "Status badges: success, warning, danger, info"),
        (".erp-alert-*", "Alert messages: success, danger, warning, info"),
        (".erp-search", "Search bar component"),
        (".erp-login-wrapper", "Login page layout"),
        (".erp-messages", "Toast notifications (auto-dismiss)"),
        (".erp-quick-action", "Dashboard quick action cards"),
        (".erp-activity-item", "Activity feed items"),
    ]
    for cls, desc in components:
        story.append(Paragraph(f"<bullet>&bull;</bullet> <b>{cls}</b> - {desc}", styles['BulletText']))

    story.append(Paragraph("8.3 Dark/Light Mode", styles['H2']))
    story.append(Paragraph(
        "Theme toggle in topbar saves preference to localStorage. "
        "Dark mode uses [data-bs-theme='dark'] CSS selectors with inverted colors. "
        "All components have dark-mode variants. Default is dark mode.",
        styles['BodyText2']
    ))
    story.append(Paragraph("8.4 Responsive Design", styles['H2']))
    story.append(Paragraph(
        "Sidebar collapses off-screen on mobile (< 992px). Menu toggle button appears on mobile. "
        "Overlay for sidebar on mobile. Two-column layouts stack on mobile.",
        styles['BodyText2']
    ))
    story.append(PageBreak())

    # ═══════════════════════════════════════════
    # 9. MANAGEMENT COMMANDS
    # ═══════════════════════════════════════════
    story.append(Paragraph("9. Management Commands", styles['H1']))
    story.append(HRFlowable(width="100%", thickness=1, color=PRIMARY, spaceAfter=12))

    story.append(Paragraph("9.1 setup_initial_data", styles['H2']))
    story.append(Paragraph(
        "Creates initial seed data:<br/>"
        "- Admin superuser (username: admin, password: admin123, role: ADMIN, branch: HQ)<br/>"
        "- Default warehouse (code: WH01, name: Main Warehouse)<br/>"
        "- Sample customers: Walk-in, Acme Corp, Global Trading<br/>"
        "- Payment modes: CASH, CARD, MOBILE, CREDIT",
        styles['BodyText2']
    ))

    story.append(Paragraph("9.2 setup_chart_of_accounts", styles['H2']))
    story.append(Paragraph(
        "Creates 19 accounts (all marked is_system_account=True):",
        styles['BodyText2']
    ))
    coa_data = [
        ["Type", "Code", "Name"],
        ["Asset", "1000", "Cash on Hand"],
        ["Asset", "1100", "Bank Account"],
        ["Asset", "1200", "Inventory"],
        ["Asset", "1300", "Accounts Receivable"],
        ["Asset", "1400", "Prepaid Expenses"],
        ["Liability", "2000", "Accounts Payable"],
        ["Liability", "2100", "Sales Tax Payable"],
        ["Liability", "2200", "Accrued Expenses"],
        ["Equity", "3000", "Owner Equity"],
        ["Equity", "3100", "Retained Earnings"],
        ["Revenue", "4000", "Sales Revenue"],
        ["Revenue", "4100", "Service Revenue"],
        ["Revenue", "4200", "Interest Income"],
        ["Expense", "5000", "Cost of Goods Sold"],
        ["Expense", "5100", "Bad Debt Expense"],
        ["Expense", "6000", "Rent Expense"],
        ["Expense", "6100", "Salary Expense"],
        ["Expense", "6200", "Utilities Expense"],
        ["Expense", "6300", "Depreciation Expense"],
    ]
    t = Table(coa_data, colWidths=[3*cm, 2*cm, 10.5*cm])
    t.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), PRIMARY),
        ('TEXTCOLOR', (0, 0), (-1, 0), white),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 9),
        ('GRID', (0, 0), (-1, -1), 0.5, HexColor("#e2e8f0")),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [white, LIGHT_GRAY]),
        ('TOPPADDING', (0, 0), (-1, -1), 4),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
        ('LEFTPADDING', (0, 0), (-1, -1), 6),
    ]))
    story.append(t)
    story.append(PageBreak())

    # ═══════════════════════════════════════════
    # 10. URL ROUTES
    # ═══════════════════════════════════════════
    story.append(Paragraph("10. URL Routes", styles['H1']))
    story.append(HRFlowable(width="100%", thickness=1, color=PRIMARY, spaceAfter=12))

    url_sections = [
        ("Root", [("/", "root_redirect"), ("/admin/", "Django admin")]),
        ("Authentication (/)", [
            ("/login/", "auth:login"), ("/logout/", "auth:logout"),
            ("/users/", "auth:user_list"), ("/users/create/", "auth:user_create"),
            ("/users/<uuid>/edit/", "auth:user_edit"), ("/profile/", "auth:profile"),
        ]),
        ("Core (/dashboard/)", [
            ("/dashboard/", "core:dashboard"), ("/dashboard/activity-log/", "core:activity_log"),
        ]),
        ("Inventory (/inventory/)", [
            ("/products/", "inventory:product_list"), ("/products/create/", "inventory:product_create"),
            ("/products/<uuid>/", "inventory:product_detail"), ("/products/<uuid>/edit/", "inventory:product_edit"),
            ("/warehouses/", "inventory:warehouse_list"), ("/warehouses/create/", "inventory:warehouse_create"),
            ("/stock/", "inventory:stock_list"), ("/stock/receive/", "inventory:receive_stock"),
            ("/stock/adjust/", "inventory:adjust_stock"), ("/movements/", "inventory:movement_list"),
            ("/low-stock/", "inventory:low_stock"), ("/categories/", "inventory:category_list"),
            ("/categories/create/", "inventory:category_create"),
        ]),
        ("Sales (/sales/)", [
            ("/customers/", "sales:customer_list"), ("/customers/create/", "sales:customer_create"),
            ("/customers/<uuid>/", "sales:customer_detail"), ("/customers/<uuid>/edit/", "sales:customer_edit"),
            ("/invoices/", "sales:invoice_list"), ("/invoices/create/", "sales:invoice_create"),
            ("/invoices/<uuid>/", "sales:invoice_detail"), ("/invoices/<uuid>/pay/", "sales:invoice_pay"),
            ("/invoices/<uuid>/void/", "sales:invoice_void"),
            ("/terminals/", "sales:terminal_list"), ("/terminals/open/", "sales:terminal_open"),
            ("/terminals/<uuid>/close/", "sales:terminal_close"),
        ]),
        ("Credits (/credits/)", [
            ("/accounts/", "credits:account_list"), ("/accounts/create/", "credits:account_create"),
            ("/accounts/<uuid>/", "credits:account_detail"), ("/accounts/<uuid>/settle/", "credits:settle"),
            ("/accounts/<uuid>/lock/", "credits:lock"), ("/accounts/<uuid>/unlock/", "credits:unlock"),
            ("/aging-report/", "credits:aging_report"),
        ]),
        ("Accounting (/accounting/)", [
            ("/accounts/", "accounting:account_list"), ("/accounts/create/", "accounting:account_create"),
            ("/accounts/<uuid>/edit/", "accounting:account_edit"),
            ("/journals/", "accounting:journal_list"), ("/journals/create/", "accounting:journal_create"),
            ("/journals/<uuid>/", "accounting:journal_detail"),
            ("/trial-balance/", "accounting:trial_balance"),
        ]),
        ("Analytics (/analytics/)", [
            ("/analytics/", "analytics:dashboard"), ("/analytics/pnl/", "analytics:pnl_report"),
            ("/analytics/top-products/", "analytics:top_products"),
            ("/analytics/inventory-turnover/", "analytics:inventory_turnover"),
            ("/analytics/sales-by-warehouse/", "analytics:sales_by_warehouse"),
        ]),
        ("Reporting (/services/)", [
            ("/services/generate/", "reporting:generate_report"),
            ("/services/status/", "reporting:report_status"),
        ]),
    ]
    for section_name, routes in url_sections:
        story.append(Paragraph(f"<b>{section_name}</b>", styles['H3']))
        for path, name in routes:
            story.append(Paragraph(f"<bullet>&bull;</bullet> {path} → {name}", styles['BulletText']))
        story.append(Spacer(1, 4))
    story.append(PageBreak())

    # ═══════════════════════════════════════════
    # 11. TESTING
    # ═══════════════════════════════════════════
    story.append(Paragraph("11. Testing", styles['H1']))
    story.append(HRFlowable(width="100%", thickness=1, color=PRIMARY, spaceAfter=12))
    story.append(Paragraph(
        "The project includes 6 test files covering accounting, inventory, sales, "
        "concurrency, and financial invariants.",
        styles['BodyText2']
    ))
    tests_data = [
        ["Test File", "Test Class", "What's Tested"],
        ["test_accounting.py", "AccountModelTest", "Account CRUD, journal posting"],
        ["", "JournalEntryTest", "Balanced/unbalanced entries"],
        ["", "DoubleEntryInvariantTest", "Account balance calculation"],
        ["test_accounting_invariants.py", "FinancialInvariantTest", "Debits==credits, item validation"],
        ["test_inventory.py", "InventoryServiceTest", "Receive, adjust, deduct, transfer"],
        ["test_sales.py", "InvoiceNumberTest", "Unique invoice number generation"],
        ["", "SalesWorkflowTest", "Basic sales workflow"],
        ["test_concurrency.py", "StockConcurrencyTest", "Thread-based concurrent deductions"],
        ["test_credit_invariants.py", "CreditInvariantTest", "Credit limits, balance accuracy"],
    ]
    t = Table(tests_data, colWidths=[4*cm, 4*cm, 7.5*cm])
    t.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), PRIMARY),
        ('TEXTCOLOR', (0, 0), (-1, 0), white),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 9),
        ('GRID', (0, 0), (-1, -1), 0.5, HexColor("#e2e8f0")),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [white, LIGHT_GRAY]),
        ('TOPPADDING', (0, 0), (-1, -1), 5),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 5),
        ('LEFTPADDING', (0, 0), (-1, -1), 6),
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
    ]))
    story.append(t)
    story.append(PageBreak())

    # ═══════════════════════════════════════════
    # 12. DEPLOYMENT
    # ═══════════════════════════════════════════
    story.append(Paragraph("12. Deployment", styles['H1']))
    story.append(HRFlowable(width="100%", thickness=1, color=PRIMARY, spaceAfter=12))

    story.append(Paragraph("12.1 Environment Variables", styles['H2']))
    story.append(Paragraph(
        "Create a .env file in my_erp_project/ with:<br/>"
        "- DJANGO_SECRET_KEY: Your secret key<br/>"
        "- DJANGO_DEBUG: True/False<br/>"
        "- DJANGO_ALLOWED_HOSTS: Comma-separated hosts<br/>"
        "- DB_NAME, DB_USER, DB_PASSWORD, DB_HOST, DB_PORT: MySQL config<br/>"
        "- SENTRY_DSN: Optional error tracking",
        styles['BodyText2']
    ))

    story.append(Paragraph("12.2 Setup Commands", styles['H2']))
    setup_text = """# Install dependencies
pip install -r requirements.txt

# Run migrations
python manage.py migrate

# Seed data
python manage.py setup_initial_data
python manage.py setup_chart_of_accounts

# Create superuser
python manage.py createsuperuser

# Run development server
python manage.py runserver

# Run with Gunicorn (production)
gunicorn config.wsgi:application -c gunicorn.conf.py"""
    story.append(Paragraph(setup_text.replace('\n', '<br/>'), styles['CodeStyle']))

    story.append(Paragraph("12.3 Production Configuration", styles['H2']))
    story.append(Paragraph(
        "- Use production.py settings (DJANGO_SETTINGS_MODULE=config.settings.production)<br/>"
        "- WhiteNoise serves static files with compression<br/>"
        "- Gunicorn with 4 workers, 120s timeout<br/>"
        "- MySQL with UTF-8 (utf8mb4) charset<br/>"
        "- HSTS enabled (1 year), secure cookies, SSL redirects<br/>"
        "- Sentry SDK for error tracking (optional)<br/>"
        "- RotatingFileHandler for logs (10MB, 5 backups)",
        styles['BodyText2']
    ))

    story.append(Paragraph("12.4 Key Architectural Patterns", styles['H2']))
    patterns = [
        "<b>Services/Selectors Pattern</b> - Write ops through services.py (@transaction.atomic), reads through selectors.py",
        "<b>Soft Delete</b> - All domain models extend BaseModel with is_deleted flag and SoftDeleteManager",
        "<b>Audit Trail</b> - Every action creates AuditLog with actor, state changes, IP, business reason",
        "<b>Row-Level Locking</b> - select_for_update() for stock deduction, settlement, terminal close",
        "<b>Double-Entry Bookkeeping</b> - Automatic journal posting on all financial transactions",
        "<b>FIFO Inventory</b> - Batch-based deduction ordered by expiry_date",
        "<b>RBAC</b> - Role-based access on every view via RoleRequiredMixin",
        "<b>UUID Primary Keys</b> - All domain models use UUID PKs",
        "<b>Dynamic Forms</b> - Invoice and Journal forms use JS for line item management",
        "<b>Report Caching</b> - Generated reports stored with TTL-based expiry",
    ]
    for p in patterns:
        story.append(Paragraph(f"<bullet>&bull;</bullet> {p}", styles['BulletText']))

    story.append(Spacer(1, 30))
    story.append(HRFlowable(width="100%", thickness=2, color=PRIMARY, spaceAfter=10))
    story.append(Paragraph(
        "<i>Document generated from ERP System v1.0 source code. "
        "For questions or support, contact the development team.</i>",
        styles['BodyText2']
    ))

    doc.build(story)
    print(f"PDF generated: {OUTPUT}")

if __name__ == "__main__":
    build_pdf()
