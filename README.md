# Hubspot Airtable Notion integrations

## Overview

This project implements a complete HubSpot OAuth integration for VectorShift's technical assessment. The implementation includes both backend (Python/FastAPI) and frontend (React) components, following the existing patterns established by Airtable and Notion integrations.


### Prerequisites
- Python 3.8+
- Node.js 16+
- Redis server
- HubSpot account (free tier works)

### Installation & Setup

1. **Clone the repository**
   ```bash
   git clone <your-repo-url>
   cd integrations_technical_assessment
   ```

2. **Set up HubSpot App**
   - Go to [HubSpot Developer Portal](https://developers.hubspot.com/)
   - Create a new app
   - Configure OAuth settings:
     - Redirect URL: `http://localhost:8000/integrations/hubspot/oauth2callback`
     - Scopes: `crm.objects.contacts.read`, `crm.objects.companies.read`, `crm.objects.deals.read`
   - Copy your Client ID and Client Secret

3. **Configure Backend**
   ```bash
   cd backend
   pip install -r requirements.txt
   ```
   
   Update `integrations/hubspot.py` with your credentials:
   ```python
   CLIENT_ID = 'your-hubspot-client-id'
   CLIENT_SECRET = 'your-hubspot-client-secret'
   ```

4. **Start Services**
   ```bash
   # Terminal 1: Start Redis
   redis-server
   
   # Terminal 2: Start Backend
   cd backend
   uvicorn main:app --reload
   
   # Terminal 3: Start Frontend
   cd frontend
   npm install
   npm start
   ```

5. **Test the Integration**
   - Open http://localhost:3000
   - Select "HubSpot" from the dropdown
   - Click "Connect to HubSpot"
   - Complete OAuth flow
   - Click "Load Data" to fetch HubSpot data

##  Project Structure

```
integrations_technical_assessment/
├── backend/
│   ├── integrations/
│   │   ├── airtable.py          # Existing Airtable integration
│   │   ├── hubspot.py          #  NEW: HubSpot integration
│   │   ├── integration_item.py # Data model for integration items
│   │   └── notion.py           # Existing Notion integration
│   ├── main.py                 # FastAPI app with routing
│   ├── redis_client.py         # Redis utilities
│   └── requirements.txt        # Python dependencies
├── frontend/
│   ├── src/
│   │   ├── integrations/
│   │   │   ├── airtable.js     # Existing Airtable component
│   │   │   ├── hubspot.js      #  NEW: HubSpot component
│   │   │   └── notion.js       # Existing Notion component
│   │   ├── data-form.js        #  UPDATED: Data display component
│   │   ├── integration-form.js  # UPDATED: Main form component
│   │   └── App.js             # Main React app
│   └── package.json           # Node.js dependencies
├── HUBSPOT_SETUP_GUIDE.md     #  NEW: Detailed setup guide
└── README.md                  #  NEW: This file
```

## 🔧 Implementation Details

### Backend Implementation (`backend/integrations/hubspot.py`)

**Key Functions:**
- `authorize_hubspot(user_id, org_id)` - Generates OAuth authorization URL
- `oauth2callback_hubspot(request)` - Handles OAuth callback and token exchange
- `get_hubspot_credentials(user_id, org_id)` - Retrieves stored credentials
- `get_items_hubspot(credentials)` - Fetches contacts, companies, and deals

**Features:**
-  OAuth 2.0 flow with PKCE-like state validation
-  Secure token storage in Redis with expiration
-  Error handling for API failures
-  Fetches up to 100 contacts, companies, and deals
-  Converts HubSpot data to IntegrationItem objects
-  Proper JSON serialization for API responses

### Frontend Implementation (`frontend/src/integrations/hubspot.js`)

**Features:**
-  React component following existing patterns
-  OAuth popup window management
-  Connection state management (connecting/connected)
-  Error handling with user-friendly messages
-  Consistent UI styling with other integrations

### UI Improvements

**Enhanced Data Display:**
-  Wider layout (max-width: 1200px)
-  Monospace font for JSON data
-  15-row multiline text field
-  Pretty-printed JSON formatting
-  Professional card-based design

**Improved Form Layout:**
-  Card-based design with subtle backgrounds
-  Full-width form fields
-  Consistent spacing and typography
-  Responsive design for different screen sizes

##  Changes Made

### Files Modified
1. **`backend/integrations/hubspot.py`** - Complete HubSpot integration implementation
2. **`backend/main.py`** - Fixed HubSpot endpoint routing
3. **`frontend/src/integrations/hubspot.js`** - New HubSpot React component
4. **`frontend/src/integration-form.js`** - Added HubSpot to integration mapping
5. **`frontend/src/data-form.js`** - Enhanced data display and formatting

### Files Created
1. **`HUBSPOT_SETUP_GUIDE.md`** - Comprehensive setup and troubleshooting guide
2. **`README.md`** - This documentation file

### Files Removed
1. **`backend/test_hubspot.py`** - Temporary test file
2. **`HUBSPOT_INSTALL_URL_REFERENCE.md`** - Redundant documentation
3. **`IMPLEMENTATION_SUMMARY.md`** - Consolidated into README
4. **`Recording 2025-10-19 130718.mp4`** - Unnecessary recording file
5. **`dump.rdb`** - Redis database dump file

##  Testing

### Manual Testing Steps
1. **OAuth Flow**: Verify popup opens and closes correctly
2. **Data Fetching**: Confirm contacts, companies, and deals are retrieved
3. **Error Handling**: Test with invalid credentials
4. **UI Responsiveness**: Check on different screen sizes

### Expected Data Format
```json
[
  {
    "id": "12345",
    "name": "John Doe",
    "type": "Contact",
    "creation_time": "2024-01-15T10:30:00Z",
    "last_modified_time": "2024-01-15T10:30:00Z",
    "parent_id": null,
    "parent_path_or_name": null,
    "url": null,
    "directory": false,
    "visibility": true
  }
]
```

##  Security Features

- **State Validation**: CSRF protection using Redis-stored state
- **Token Security**: Access tokens stored temporarily with expiration
- **Error Handling**: Comprehensive error handling without exposing sensitive data
- **OAuth Best Practices**: Follows HubSpot's recommended OAuth implementation

##  Deployment Considerations

### Environment Variables
For production deployment, move credentials to environment variables:
```python
CLIENT_ID = os.environ.get('HUBSPOT_CLIENT_ID')
CLIENT_SECRET = os.environ.get('HUBSPOT_CLIENT_SECRET')
```

### Production URLs
Update redirect URIs for production:
```python
REDIRECT_URI = 'https://yourdomain.com/integrations/hubspot/oauth2callback'
```

##  Additional Resources

- [HubSpot OAuth Documentation](https://developers.hubspot.com/docs/api/working-with-oauth)
- [HubSpot CRM API Reference](https://developers.hubspot.com/docs/api/crm/contacts)
- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [React Documentation](https://reactjs.org/docs/)

