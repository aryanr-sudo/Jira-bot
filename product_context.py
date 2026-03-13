# Indigo Airlines - Comprehensive Product Context

INDIGO_PRODUCT_CONTEXT = """
# IndiGo Airlines - Product & Technical Context

## Company Overview
IndiGo (InterGlobe Aviation Limited) is India's largest airline with 60%+ domestic market share. 
Known for on-time performance, affordable fares, and customer-centric services.

## Digital Platforms
- **Web**: indigo.com (desktop/mobile web)
- **Mobile Apps**: iOS and Android native apps
- **6SKI**: Self-service kiosks at airports
- **Droid**: Airport staff handheld devices
- **Email**: Automated email systems for booking confirmations, boarding passes

## Technology Stack
### Frontend
- **Web**: React.js, Next.js for SSR
- **Mobile**: React Native (iOS & Android)
- **6SKI/Droid**: Custom embedded solutions

### Backend
- **Core System**: Navitaire (Airline reservation system)
- **APIs**: RESTful APIs, GraphQL for complex queries
- **Backend Services**: .NET
- **Database**: PostgreSQL (transactional), MongoDB (user profiles), Redis (caching)

### Integration Systems
- **Payment**: Razorpay, PayU, PayPal, Credit/Debit cards, UPI, Wallets
- **SSO/Auth**: OAuth 2.0, SAML, Google/Facebook login
- **Notifications**: Firebase Cloud Messaging, SMS (Twilio), Email (SendGrid)
- **Flight Data**: Amadeus, SITA flight information systems

### Infrastructure
- **Cloud**: AWS (Primary), Azure (Backup)
- **CDN**: CloudFront
- **Monitoring**: New Relic, Datadog
- **CI/CD**: Jenkins, Docker, Kubernetes

## Key Features & Modules

### 1. Booking Engine
- Flight search (One-way, Round-trip, Multi-city)
- Seat selection during booking
- Ancillary services (meals, baggage, insurance)
- Fare types: Saver, Flex, Stretch (Business), Stretch+ (Business Plus)
- Class types: Economy, Business
- Codeshare flights (Domestic & International)

### 2. Check-in System
- Web check-in (up to 48 hours before departure)
- Mobile check-in
- Kiosk check-in (6SKI)
- Seat selection during check-in
- Boarding pass generation (PDF, Email, Passbook/Wallet)
- Baggage tag printing

### 3. Boarding Pass Standards
- **Current**: IATA Bar Code Boarding Pass (BCBP) Standard
- **Upgrade Target**: IATA STD V5 barcode (M1 format)
- **Elements**: PNR, Flight details, Passenger name, Seat, Class, Fare type, Special services (FAST)
- **Formats**: QR Code, PDF417, Code 128

### 4. 6E Rewards (Loyalty Program)
- Points earning on flights and partner services
- Tier levels: Blue, Silver, Gold, Platinum
- Points redemption for flights, upgrades, ancillaries
- Co-branded credit cards integration

### 5. Trip Management
- View upcoming trips
- Modify bookings (seat changes, meal additions)
- Cancel and refund requests
- Flight status and notifications
- Delay/cancellation alerts

### 6. Ancillary Services
- **6E Prime**: Priority services (check-in, boarding, baggage)
- **6E Flex**: Flexible date changes
- **Meals**: Pre-book meals (vegetarian, non-veg, special dietary)
- **Baggage**: Extra baggage purchase
- **Insurance**: Travel insurance integration
- **Lounge Access**: Premium lounge bookings

## Passenger Journey Types

### Domestic Travel
- **Sectors**: Direct, Connecting, Round-trip, Multi-city
- **Airports**: DEL, BOM, BLR, MAA, CCU, HYD, GOI, etc.
- **Class Types**: Economy, Stretch (Business)

### International Travel  
- **Key Routes**: 
  - Middle East: DXB, DOH, AUH, RUH, JED
  - Southeast Asia: SGP, BKK, KUL
  - Europe: LHR (London), CPH (Copenhagen)
- **Sectors**: Direct, Connecting with domestic leg (codeshare)
- **Class Types**: Economy, Stretch Business

## Fare Types & Benefits

### Economy Fares
- **Saver**: Basic fare, limited flexibility
- **Flex**: Date/time changes allowed

### Business Fares (Stretch)
- **Stretch Business**: Premium seats, priority services
- **Stretch+ Business**: Enhanced services, lounge access
- **Special Benefits**: 
  - FAST (Fast Track Security)
  - Priority boarding
  - Extra baggage allowance
  - Premium meals
  - Lounge access (Stretch+)

## Persona Types
- **Anonymous Users**: Browsing, searching flights
- **Members**: Registered users with profile
- **6E Rewards Members**: Loyalty program members (Blue/Silver/Gold/Platinum)
- **Corporate Travelers**: Business accounts with special agreements
- **Travel Agents**: Third-party booking agents

## Components & Services Architecture

### Mobile-Frontend
- UI/UX components (React Native)
- Booking flow screens
- Check-in module
- Profile management
- 6E Rewards integration

### Mobile-Backend
- API gateway
- Business logic services
- Session management
- Caching layer

### Booking-Engine
- Flight search algorithms
- Seat availability management
- Pricing engine
- Inventory management

### Payment-Service
- Payment gateway integration
- Transaction processing
- Refund management
- Payment method tokenization

### User-Service
- Authentication & authorization
- Profile management
- SSO integration
- Preferences storage

### Notification-Service
- Push notifications (FCM)
- SMS gateway (Twilio)
- Email service (SendGrid)
- Notification preferences
- Template management

### Loyalty-Service
- Points calculation
- Tier management
- Points redemption
- Co-brand card integration

### Check-in-Service
- Web check-in logic
- Boarding pass generation
- Seat selection
- Baggage tag printing

### Barcode-Service
- IATA BCBP standard implementation
- QR code generation
- M1 string encoding
- Special services encoding (FAST, Priority)

### Database
- Booking data (PostgreSQL)
- User profiles (MongoDB)
- Session cache (Redis)
- Loyalty points (PostgreSQL)

## Testing Requirements

### Functional Testing
- **Unit Tests**: Jest (React Native), Mocha (Node.js)
- **Integration Tests**: API testing with Postman/Newman
- **E2E Tests**: Detox (mobile), Selenium (web)

### Non-Functional Testing
- **Performance**: Load testing with JMeter (10,000+ concurrent users)
- **Security**: OWASP compliance, penetration testing
- **Accessibility**: WCAG 2.1 AA compliance
- **Compatibility**: Cross-browser (Chrome, Safari, Firefox), iOS 13+, Android 8+

### QA Scenarios - Critical Paths
1. **Booking Flow**: Search → Select → Payment → Confirmation
2. **Check-in Flow**: Retrieve booking → Select seat → Generate boarding pass
3. **Payment Flow**: Add to cart → Payment gateway → Success/Failure handling
4. **Barcode Scan**: Generate boarding pass → QR scan → Validate special services
5. **Loyalty**: Earn points → View balance → Redeem → Update tier

## Story Points Guidelines
- **1 point**: Configuration changes, minor UI tweaks, simple bug fixes
- **2 points**: Small features (new button, simple form), minor API changes
- **3 points**: New screens with moderate logic, API endpoint development
- **5 points**: Complex screens with multiple integrations, business logic modules
- **8 points**: Major features spanning multiple components (e.g., seat selection module)
- **13 points**: Large features requiring architecture changes (e.g., barcode upgrade)
- **21 points**: Epic-level initiatives spanning multiple sprints (e.g., new booking engine)

## Labels Convention
### Platform
- web, mobile-ios, mobile-android, 6ski, droid, email

### Feature Area
- booking, checkin, payment, loyalty, profile, notifications, ancillary, barcode

### Priority
- critical, high-priority, medium-priority, low-priority, enhancement

### Technical
- api, backend, frontend, database, integration, performance, security

### Status
- needs-design, needs-review, blocked, tech-debt, refactor

### Travel Type
- domestic, international, codeshare

### Passenger Type
- anonymous, member, rewards, corporate

## Common Integration Points
- **Navitaire**: Core reservation system, flight inventory
- **Amadeus**: Flight data, schedules
- **Payment Gateways**: Razorpay, PayU, PayPal
- **SMS Gateway**: Twilio for OTP and notifications
- **Email Service**: SendGrid for transactional emails
- **Analytics**: Google Analytics, Mixpanel
- **Crash Reporting**: Crashlytics, Sentry

## Compliance & Standards
- **PCI DSS**: Payment card data security
- **IATA Standards**: BCBP barcode, NDC (New Distribution Capability)
- **GDPR**: User data privacy (EU passengers)
- **IT Act 2000**: Indian data protection laws
- **Accessibility**: WCAG 2.1 Level AA

## Key Metrics & KPIs
- Booking conversion rate
- Average booking value
- Check-in completion rate
- App crash rate < 0.1%
- API response time < 500ms (P95)
- Payment success rate > 98%
- Customer satisfaction score (NPS)
"""

# Component mapping remains the same
COMPONENT_MAPPING = {
    "frontend": "Mobile-Frontend",
    "ui": "Mobile-Frontend",
    "react native": "Mobile-Frontend",
    "screen": "Mobile-Frontend",
    "mobile": "Mobile-Frontend",
    
    "backend": "Mobile-Backend",
    "api": "Mobile-Backend",
    "server": "Mobile-Backend",
    "node": "Mobile-Backend",
    
    "payment": "Payment-Service",
    "razorpay": "Payment-Service",
    "transaction": "Payment-Service",
    "gateway": "Payment-Service",
    
    "booking": "Booking-Engine",
    "flight search": "Booking-Engine",
    "search": "Booking-Engine",
    "seat selection": "Booking-Engine",
    
    "notification": "Notification-Service",
    "push": "Notification-Service",
    "email": "Notification-Service",
    "sms": "Notification-Service",
    
    "auth": "User-Service",
    "login": "User-Service",
    "profile": "User-Service",
    "sso": "User-Service",
    
    "loyalty": "Loyalty-Service",
    "rewards": "Loyalty-Service",
    "6e rewards": "Loyalty-Service",
    "points": "Loyalty-Service",
    
    "checkin": "Check-in-Service",
    "check-in": "Check-in-Service",
    "boarding pass": "Check-in-Service",
    
    "barcode": "Barcode-Service",
    "qr code": "Barcode-Service",
    "bcbp": "Barcode-Service",
    "scan": "Barcode-Service",
    
    "database": "Database",
    "db": "Database",
    "schema": "Database"
}

def get_components_from_text(text: str) -> list:
    """Extract relevant components based on text analysis"""
    text_lower = text.lower()
    components = set()
    
    for keyword, component in COMPONENT_MAPPING.items():
        if keyword in text_lower:
            components.add(component)
    
    return list(components)