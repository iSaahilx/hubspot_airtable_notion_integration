# hubspot.py

import json
import secrets
from fastapi import Request, HTTPException
from fastapi.responses import HTMLResponse
import httpx
import asyncio
import base64
import requests
from integrations.integration_item import IntegrationItem

from redis_client import add_key_value_redis, get_value_redis, delete_key_redis

# HubSpot OAuth credentials - you'll need to create these in your HubSpot app
CLIENT_ID = '386a6d94-f030-4939-8e9a-821890aa6097'
CLIENT_SECRET = '507a0824-88c5-49d5-9ad2-8c7bdc57b87f'
REDIRECT_URI = 'http://localhost:8000/integrations/hubspot/oauth2callback'

# HubSpot OAuth scopes - adjust based on what data you want to access
SCOPES = 'crm.objects.contacts.read crm.objects.companies.read crm.objects.deals.read'

async def authorize_hubspot(user_id, org_id):
    """Generate HubSpot OAuth authorization URL"""
    state_data = {
        'state': secrets.token_urlsafe(32),
        'user_id': user_id,
        'org_id': org_id
    }
    encoded_state = base64.urlsafe_b64encode(json.dumps(state_data).encode('utf-8')).decode('utf-8')
    
    # Store state in Redis for validation
    await add_key_value_redis(f'hubspot_state:{org_id}:{user_id}', json.dumps(state_data), expire=600)
    
    # Build HubSpot install URL (OAuth) - this is the format HubSpot provides
    auth_url = (
        f'https://app.hubspot.com/oauth/authorize'
        f'?client_id={CLIENT_ID}'
        f'&scope={SCOPES}'
        f'&redirect_uri={REDIRECT_URI}'
        f'&state={encoded_state}'
    )
    
    return auth_url

async def oauth2callback_hubspot(request: Request):
    """Handle HubSpot OAuth callback"""
    # Check for errors
    if request.query_params.get('error'):
        raise HTTPException(status_code=400, detail=request.query_params.get('error_description'))
    
    code = request.query_params.get('code')
    encoded_state = request.query_params.get('state')
    
    if not code or not encoded_state:
        raise HTTPException(status_code=400, detail='Missing code or state parameter')
    
    # Decode and validate state
    try:
        state_data = json.loads(base64.urlsafe_b64decode(encoded_state).decode('utf-8'))
    except Exception:
        raise HTTPException(status_code=400, detail='Invalid state parameter')
    
    original_state = state_data.get('state')
    user_id = state_data.get('user_id')
    org_id = state_data.get('org_id')
    
    # Verify state matches what we stored
    saved_state = await get_value_redis(f'hubspot_state:{org_id}:{user_id}')
    if not saved_state or original_state != json.loads(saved_state).get('state'):
        raise HTTPException(status_code=400, detail='State does not match.')
    
    # Exchange code for access token
    async with httpx.AsyncClient() as client:
        response, _ = await asyncio.gather(
            client.post(
                'https://api.hubapi.com/oauth/v1/token',
                data={
                    'grant_type': 'authorization_code',
                    'client_id': CLIENT_ID,
                    'client_secret': CLIENT_SECRET,
                    'redirect_uri': REDIRECT_URI,
                    'code': code
                },
                headers={
                    'Content-Type': 'application/x-www-form-urlencoded',
                }
            ),
            delete_key_redis(f'hubspot_state:{org_id}:{user_id}'),
        )
    
    if response.status_code != 200:
        raise HTTPException(status_code=400, detail=f'Token exchange failed: {response.text}')
    
    # Store credentials in Redis
    credentials = response.json()
    await add_key_value_redis(f'hubspot_credentials:{org_id}:{user_id}', json.dumps(credentials), expire=600)
    
    # Return HTML to close the popup window
    close_window_script = """
    <html>
        <script>
            window.close();
        </script>
    </html>
    """
    return HTMLResponse(content=close_window_script)

async def get_hubspot_credentials(user_id, org_id):
    """Retrieve stored HubSpot credentials"""
    credentials = await get_value_redis(f'hubspot_credentials:{org_id}:{user_id}')
    if not credentials:
        raise HTTPException(status_code=400, detail='No credentials found.')
    
    credentials = json.loads(credentials)
    await delete_key_redis(f'hubspot_credentials:{org_id}:{user_id}')
    
    return credentials

def create_integration_item_metadata_object(response_json: dict, item_type: str) -> IntegrationItem:
    """Create IntegrationItem from HubSpot API response"""
    integration_item_metadata = IntegrationItem(
        id=response_json.get('id', ''),
        name=response_json.get('properties', {}).get('name', response_json.get('properties', {}).get('email', 'Unknown')),
        type=item_type,
        creation_time=response_json.get('createdAt'),
        last_modified_time=response_json.get('updatedAt'),
    )
    
    return integration_item_metadata

async def get_items_hubspot(credentials) -> list[IntegrationItem]:
    """Fetch HubSpot data and return list of IntegrationItem objects"""
    credentials = json.loads(credentials)
    access_token = credentials.get('access_token')
    
    if not access_token:
        raise HTTPException(status_code=400, detail='No access token found in credentials')
    
    list_of_integration_item_metadata = []
    
    # Fetch contacts
    try:
        contacts_response = requests.get(
            'https://api.hubapi.com/crm/v3/objects/contacts',
            headers={'Authorization': f'Bearer {access_token}'},
            params={'limit': 100}
        )
        
        if contacts_response.status_code == 200:
            contacts_data = contacts_response.json()
            for contact in contacts_data.get('results', []):
                list_of_integration_item_metadata.append(
                    create_integration_item_metadata_object(contact, 'Contact')
                )
    except Exception as e:
        print(f"Error fetching contacts: {e}")
    
    # Fetch companies
    try:
        companies_response = requests.get(
            'https://api.hubapi.com/crm/v3/objects/companies',
            headers={'Authorization': f'Bearer {access_token}'},
            params={'limit': 100}
        )
        
        if companies_response.status_code == 200:
            companies_data = companies_response.json()
            for company in companies_data.get('results', []):
                list_of_integration_item_metadata.append(
                    create_integration_item_metadata_object(company, 'Company')
                )
    except Exception as e:
        print(f"Error fetching companies: {e}")
    
    # Fetch deals
    try:
        deals_response = requests.get(
            'https://api.hubapi.com/crm/v3/objects/deals',
            headers={'Authorization': f'Bearer {access_token}'},
            params={'limit': 100}
        )
        
        if deals_response.status_code == 200:
            deals_data = deals_response.json()
            for deal in deals_data.get('results', []):
                list_of_integration_item_metadata.append(
                    create_integration_item_metadata_object(deal, 'Deal')
                )
    except Exception as e:
        print(f"Error fetching deals: {e}")
    
    # Convert IntegrationItem objects to dictionaries for proper JSON serialization
    serialized_items = []
    for item in list_of_integration_item_metadata:
        item_dict = {
            'id': item.id,
            'name': item.name,
            'type': item.type,
            'creation_time': item.creation_time,
            'last_modified_time': item.last_modified_time,
            'parent_id': item.parent_id,
            'parent_path_or_name': item.parent_path_or_name,
            'url': item.url,
            'directory': item.directory,
            'visibility': item.visibility
        }
        serialized_items.append(item_dict)
    
    print(f'HubSpot integration items: {serialized_items}')
    return serialized_items