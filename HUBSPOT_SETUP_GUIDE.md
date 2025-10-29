# HubSpot Integration Setup Guide

## Overview
Quick setup guide for testing the HubSpot integration implementation.

## Prerequisites
- HubSpot account (free tier works)
- Redis server
- Python 3.8+
- Node.js 16+

## Step 1: Create HubSpot App

1. Go to [HubSpot Developer Portal](https://developers.hubspot.com/)
2. Sign in with your HubSpot account
3. Click "Create app" or go to https://developers.hubspot.com/docs/api/creating-an-app
4. Fill in the app details:
   - **App name**: VectorShift Integration Test
   - **Description**: Test app for VectorShift technical assessment
5. After creating the app, go to the "Auth" tab
6. Configure OAuth settings:
   - **Redirect URL**: `http://localhost:8000/integrations/hubspot/oauth2callback`
   - **Scopes**: Select the following scopes:
     - `crm.objects.contacts.read`
     - `crm.objects.companies.read` 
     - `crm.objects.deals.read`
7. Copy your **Client ID** and **Client Secret**
8. **Important**: HubSpot will show you a "Sample install URL" on the Auth page. This URL format is what our integration uses - it includes the proper OAuth parameters and scope configuration.   

## Step 2: Understanding the Install URL

HubSpot provides a "Sample install URL" that looks like this:
```
https://app.hubspot.com/oauth/authorize?client_id=xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx&scope=contacts%20automation&redirect_uri=https://www.example.com/
```

Our integration dynamically builds this URL using:
- Your `CLIENT_ID` 
- The configured `SCOPES` (contacts, companies, deals)
- The `REDIRECT_URI` (localhost callback)
- A `state` parameter for security

The URL format is exactly what HubSpot expects for OAuth authorization.

## Step 3: Update Backend Configuration

1. Open `integrations_technical_assessment/backend/integrations/hubspot.py`
2. Replace the placeholder credentials:
   ```python
   CLIENT_ID = 'your-actual-client-id-here'
   CLIENT_SECRET = 'your-actual-client-secret-here'
   ```

## Step 4: Start Required Services

### Start Redis
```bash
redis-server
```

### Start Backend
```bash
cd integrations_technical_assessment/backend
uvicorn main:app --reload
```

### Start Frontend
```bash
cd integrations_technical_assessment/frontend
npm install
npm start
```

## Step 5: Test the Integration

1. Open your browser and go to `http://localhost:3000`
2. You should see the integration form with three options: Notion, Airtable, and HubSpot
3. Select "HubSpot" from the dropdown
4. Click "Connect to HubSpot"
5. A popup window will open with HubSpot's OAuth authorization page
6. Sign in to your HubSpot account and authorize the app
7. The popup will close automatically
8. The button should change to "HubSpot Connected" (green)
9. Click "Load Data" to fetch HubSpot data
10. The data should appear in the text field below

## Expected Data Structure

The integration will fetch:
- **Contacts**: Up to 100 contacts from your HubSpot account
- **Companies**: Up to 100 companies from your HubSpot account  
- **Deals**: Up to 100 deals from your HubSpot account

Each item will be converted to an `IntegrationItem` object with:
- `id`: HubSpot object ID
- `name`: Contact name, company name, or deal name
- `type`: "Contact", "Company", or "Deal"
- `creation_time`: When the object was created
- `last_modified_time`: When the object was last updated

## Troubleshooting

### Common Issues

1. **"No credentials found" error**: 
   - Make sure you completed the OAuth flow
   - Check that Redis is running
   - Verify the redirect URL matches exactly

2. **"Token exchange failed" error**:
   - Verify your Client ID and Client Secret are correct
   - Check that the redirect URL in HubSpot matches the one in the code
   - Ensure the scopes are properly configured
   - Verify the install URL format matches HubSpot's sample install URL

3. **"State does not match" error**:
   - This usually indicates a timing issue or Redis problem
   - Restart Redis and try again

4. **No data loaded**:
   - Check if your HubSpot account has contacts, companies, or deals
   - Verify the API scopes are correctly set
   - Check the browser console and backend logs for errors

### Debug Mode

To see detailed logs, check the backend terminal output. The integration will print:
- OAuth flow status
- API response status codes
- Final list of integration items

## Code Structure

### Backend (`hubspot.py`)
- `authorize_hubspot()`: Generates OAuth URL with state validation
- `oauth2callback_hubspot()`: Handles OAuth callback and token exchange
- `get_hubspot_credentials()`: Retrieves stored credentials
- `get_items_hubspot()`: Fetches data from HubSpot APIs

### Frontend (`hubspot.js`)
- `HubSpotIntegration`: React component for OAuth flow
- Handles popup window management
- Updates UI state based on connection status

### Integration Points
- Added to `integration-form.js` mapping
- Added to `data-form.js` endpoint mapping
- Backend routes already configured in `main.py`

## Security Notes

- The integration uses PKCE-like state validation for security
- Credentials are stored temporarily in Redis with expiration
- All API calls use Bearer token authentication
- The OAuth flow follows HubSpot's recommended practices

## Next Steps

Once the basic integration is working, you can:
1. Add more HubSpot object types (tickets, products, etc.)
2. Implement pagination for large datasets
3. Add error handling for specific HubSpot API errors
4. Implement token refresh functionality
5. Add data filtering and search capabilities
