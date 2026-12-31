# KeeshaMortgageVault — Customer and Administrator Access Plan

> **Scope Notice (Week 1):** This document defines the role model, route access matrix, required customer data, and Django authentication/permission architecture for **KeeshaMortgageVault**. Actual registration, login views, customer profiles, dashboards, calculators, and approval workflows will be implemented in upcoming weeks.

---

## 1. Access Control Foundation

KeeshaMortgageVault uses Django's built-in authentication and authorization framework (`django.contrib.auth`, `django.contrib.sessions`, and `django.contrib.contenttypes`) as the single source of truth for identity, session management, role separation, and permissions.

Core security principles:
- **Deny-by-default for private routes:** Every customer or staff endpoint explicitly enforces authentication and ownership/role checks.
- **Object-level ownership isolation:** Authenticated customers may only view, modify, or upload records belonging to their own user account (`request.user`).
- **Separation of Customer vs. Staff privileges:** Standard customer accounts (`is_staff=False`, `is_superuser=False`) can never access Django Admin (`/admin/`) or staff management views.
- **Least privilege for Staff:** Staff permissions are granted via Django `Group` memberships and fine-grained model/custom permissions rather than making every staff member a `superuser`.

---

## 2. Identified Roles

### Role 1: Public Visitor (Unauthenticated)
Anyone browsing the public-facing informational pages prior to logging in.

### Role 2: Customer (`is_authenticated=True`, `is_staff=False`)
Registered mortgage seekers using the self-service portal. Planned capabilities:
- Customer registration and login (plus logout and password management)
- Customer profile management
- Mortgage options browsing and mortgage calculator access
- Consultation and appointment booking
- Customer document uploads (stored securely and isolated per customer)
- Customer enquiry submission and status tracking
- Customer dashboard (centralized view of saved calculations, appointments, documents, and enquiries)

### Role 3: Administrator / Staff (`is_authenticated=True`, `is_staff=True`)
Authorized mortgage advisors, document reviewers, and operations staff. Planned capabilities:
- Customer management (viewing customer profiles, active status, and enquiry/consultation history)
- Mortgage information management (creating, updating, and publishing mortgage product options and rate parameters)
- Consultation management (confirming, rescheduling, completing, or cancelling customer bookings)
- Document review (inspecting uploaded customer documents, recording review status/notes)
- Enquiry management (triaging, responding to, and closing customer enquiries)
- Dashboard management (staff/admin operational overview across customers, consultations, documents, and enquiries)

### Role 4: Superuser (`is_superuser=True`, `is_staff=True`)
System owner / lead technical administrator with full Django Admin access, user/group administration, and system configuration authority.

---

## 3. Page & Feature Access Matrix

| Module / App | Feature / Page | Public (Anonymous) | Customer (Logged In) | Staff / Admin (`is_staff=True`) | Protection Mechanism |
|---|---|---|---|---|---|
| `website` | Homepage (`/`) & public informational pages (About, Services, FAQ, Privacy) | **Allowed** | **Allowed** | **Allowed** | Public view (no login required) |
| `accounts` | Customer registration & login (`/accounts/...`) | **Allowed** (unauthenticated flow) | Redirect to dashboard if already logged in | Redirect / standard auth | Built-in auth views / forms |
| `accounts` | Logout & password change | Denied | **Allowed** (own account) | **Allowed** (own account) | `@login_required` + POST logout |
| `accounts` | Customer profile view & edit | Denied | **Allowed** (own profile only) | View / manage via Staff or Admin | `@login_required` + `request.user` ownership filter |
| `accounts` | Customer management (list, view, activate/deactivate) | Denied | Denied | **Allowed** (with permissions) | `@staff_member_required` / `PermissionRequiredMixin` |
| `mortgages` | Public mortgage overview & informational options | **Allowed** | **Allowed** | **Allowed** | Public read-only view |
| `mortgages` | Interactive mortgage calculator & saved customer mortgage options | Limited public preview / Denied for saved customer tools | **Allowed** (calculator + saved comparisons) | **Allowed** | `@login_required` for customer-saved calculator & options |
| `mortgages` | Mortgage product & rate management (CRUD) | Denied | Denied | **Allowed** (`mortgages.*` permissions) | Staff check + `PermissionRequiredMixin` |
| `consultations` | Consultation booking & viewing own appointments | Denied | **Allowed** (own bookings only) | **Allowed** (all bookings) | `@login_required` + customer ownership filter |
| `consultations` | Consultation scheduling, status updates & management | Denied | Denied | **Allowed** (`consultations.*` permissions) | Staff check + `PermissionRequiredMixin` |
| `documents` | Customer document upload & viewing own uploaded files | Denied | **Allowed** (own documents only) | **Allowed** (review access) | `@login_required` + protected download view (never expose private files unauthenticated) |
| `documents` | Document review, verification status & staff notes | Denied | Denied | **Allowed** (`documents.*` + custom review permission) | Staff check + `PermissionRequiredMixin` |
| `enquiries` | General public contact enquiry submission (if exposed publicly) | **Allowed** (public contact form only) | **Allowed** | **Allowed** | Public POST with CSRF protection |
| `enquiries` | Customer enquiry submission & tracked enquiry history | Denied | **Allowed** (own enquiries) | **Allowed** (all enquiries) | `@login_required` + customer ownership filter |
| `enquiries` | Enquiry management (assign, reply, resolve) | Denied | Denied | **Allowed** (`enquiries.*` permissions) | Staff check + `PermissionRequiredMixin` |
| `dashboard` | Customer dashboard (`/dashboard/`) | Denied | **Allowed** (own summary data) | Redirects or scoped view | `@login_required` |
| `dashboard` | Admin / Staff management dashboard | Denied | Denied | **Allowed** | `@staff_member_required` / `UserPassesTestMixin` |
| `admin` | Django Admin Site (`/admin/`) | Denied | Denied | **Allowed** (restricted by model permissions) | Built-in `admin.site` (`is_active` & `is_staff`) |

---

## 4. Basic Required Customer Information

To keep onboarding friction low while supporting mortgage consultations, document submissions, and enquiries, customer data will be split between Django's core `User` model and a dedicated customer profile model in `apps.accounts` (in upcoming weeks):

### A. Core Authentication Fields (`django.contrib.auth.models.User`)
- **Username or Email** (unique login identifier; email required and validated)
- **First Name** (required)
- **Last Name** (required)
- **Email Address** (required, unique, used for account communication)
- **Password** (hashed automatically by Django using PBKDF2/Argon2 password hashers and validated via `AUTH_PASSWORD_VALIDATORS`)

### B. Basic Customer Profile Fields (Planned in `apps.accounts`)
- **Phone Number** (required for consultation coordination and enquiry follow-up)
- **City / Region or Correspondence Address** (basic location context for mortgage eligibility guidance)
- **Preferred Contact Method** (e.g., Email or Phone)
- **Account Metadata** (`created_at`, `updated_at`, consent/privacy acknowledgment timestamp)

> **Data Minimization Note:** Highly sensitive financial records (pay slips, bank statements, IDs) are **not** stored inside the basic profile; they will live in the dedicated `apps.documents` module with restricted access controls.

---

## 5. How Django Authentication, Staff Status, Groups, and Permissions Will Be Used

### 5.1 Authentication & Sessions (`settings.py` Foundation)
- **`AuthenticationMiddleware` & `SessionMiddleware`:** Persist authenticated user identity across requests via database-backed sessions (`SESSION_ENGINE = 'django.contrib.sessions.backends.db'`).
- **Cookie & CSRF Protection:** `SESSION_COOKIE_HTTPONLY = True` prevents client-side script access to session cookies; `SESSION_COOKIE_SAMESITE = 'Lax'` and `CsrfViewMiddleware` protect state-changing requests. In production (`DEBUG=False`), `SESSION_COOKIE_SECURE = True` and `CSRF_COOKIE_SECURE = True` enforce HTTPS-only cookies.
- **Auth Redirect Defaults:** `LOGIN_URL = '/accounts/login/'`, `LOGIN_REDIRECT_URL = '/dashboard/'`, and `LOGOUT_REDIRECT_URL = '/'` establish consistent navigation behavior once auth views are added.
- **Password Security:** All passwords must satisfy Django's `AUTH_PASSWORD_VALIDATORS` (`UserAttributeSimilarityValidator`, `MinimumLengthValidator`, `CommonPasswordValidator`, `NumericPasswordValidator`).

### 5.2 Staff Status (`is_staff`) vs. Superuser (`is_superuser`)
- **Customers:** Registered via customer signup with `is_staff = False` and `is_superuser = False`.
- **Staff / Advisors:** Created or promoted only by an administrator with `is_staff = True` and `is_superuser = False`.
- **Superusers:** Reserved strictly for system maintenance (`is_staff = True`, `is_superuser = True`).

### 5.3 Django Groups (`auth.Group`)
Instead of assigning individual permissions to each user manually, Django `Group`s will organize permissions consistently:

1. **`Customer` Group** (optional default group for all self-registered customers)
   - View published mortgage options
   - Add/view own consultations, documents, and enquiries
2. **`Mortgage Advisor / Staff` Group** (`is_staff = True`)
   - `accounts`: `view_user` / view customer profiles (read/support without deleting superusers)
   - `mortgages`: `view`, `add`, `change` mortgage options
   - `consultations`: `view`, `change` consultations (manage schedule/status)
   - `documents`: `view`, `change` documents + custom permission (e.g., `documents.review_document`)
   - `enquiries`: `view`, `change` enquiries
3. **`Operations Manager / Admin` Group** (`is_staff = True`)
   - Full `view`, `add`, `change`, `delete` permissions across `mortgages`, `consultations`, `documents`, `enquiries`, and customer profile records, plus permission to manage `Mortgage Advisor / Staff` assignments in Django Admin.

### 5.4 View Enforcement Patterns (Planned for Future Weeks)
- **Function-Based Views (FBVs):**
  - Customer views: `@login_required` + explicit `queryset.filter(user=request.user)` or `get_object_or_404(..., user=request.user)`
  - Staff views: `@login_required`, `@user_passes_test(lambda u: u.is_staff)` (or `@staff_member_required`), and `@permission_required('app.codename', raise_exception=True)`
- **Class-Based Views (CBVs):**
  - Customer views: `LoginRequiredMixin` + `get_queryset()` scoped to `self.request.user`
  - Staff views: `LoginRequiredMixin`, `UserPassesTestMixin` (`test_func` checking `is_staff`), and `PermissionRequiredMixin`
- **Messages Integration:** Access denials, login/logout confirmations, and submission outcomes will use Django's `messages` framework (`SESSION`-backed storage configured in `settings.py`).
