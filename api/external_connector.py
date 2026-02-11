import requests
from typing import Dict, List, Any
from .models import ExternalSystem

class ExternalSystemConnector:
    """
    Universal connector to fetch data from external systems
    """
    
    def __init__(self, system: ExternalSystem):
        self.system = system
        self.base_url = system.base_url.rstrip('/')
        self.headers = self._build_headers()
    
    def _build_headers(self) -> Dict[str, str]:
        """Build authentication headers"""
        headers = {'Content-Type': 'application/json'}
        
        if self.system.api_key:
            headers['X-API-Key'] = self.system.api_key
        
        if self.system.auth_token:
            headers['Authorization'] = f'Bearer {self.system.auth_token}'
        
        return headers
    
    def fetch_data(self, endpoint_path: str, field_mapping: Dict = None, response_format: str = 'auto') -> List[Dict[str, Any]]:
        """Fetch data from external system endpoint"""
        try:
            url = f"{self.base_url}{endpoint_path}"
            response = requests.get(url, headers=self.headers, timeout=10)
            response.raise_for_status()
            
            data = response.json()
            
            # Handle different response formats based on configuration
            if response_format == 'array':
                items = data if isinstance(data, list) else []
            elif response_format == 'data':
                items = data.get('data', []) if isinstance(data, dict) else []
            elif response_format == 'results':
                items = data.get('results', []) if isinstance(data, dict) else []
            elif response_format == 'items':
                items = data.get('items', []) if isinstance(data, dict) else []
            else:  # auto detect
                if isinstance(data, dict) and 'data' in data:
                    items = data['data']
                elif isinstance(data, dict) and 'results' in data:
                    items = data['results']
                elif isinstance(data, dict) and 'items' in data:
                    items = data['items']
                elif isinstance(data, list):
                    items = data
                else:
                    items = []
            
            # Map fields to WeSend format (show all responses)
            return [self._map_fields(item, field_mapping) for item in items]
        
        except Exception as e:
            print(f"Error fetching data from {self.system.name}: {str(e)}")
            return []
    
    def _map_fields(self, external_data: Dict, field_mapping: Dict = None) -> Dict:
        """Map external system fields to WeSend format"""
        # Handle nested attributes (like BillQ format)
        if 'attributes' in external_data:
            attributes = external_data['attributes']
        else:
            attributes = external_data
        
        # Return all fields from the response
        mapped_data = {
            'source_system': self.system.name,
            'source_id': str(external_data.get('id', external_data.get('ledgerCode', ''))),
        }
        
        # Add all attributes from the response
        mapped_data.update(attributes)
        
        return mapped_data
    



def get_all_customers_from_external_systems() -> List[Dict[str, Any]]:
    """
    Fetch customers from all active external systems
    """
    from .models import ExternalSystem
    all_customers = []
    
    active_systems = ExternalSystem.objects.filter(is_active=True)
    
    for system in active_systems:
        if not system.endpoints:
            continue
            
        for endpoint in system.endpoints:
            if not endpoint.get('is_active', True):
                continue
                
            connector = ExternalSystemConnector(system)
            customers = connector.fetch_data(
                endpoint['endpoint_path'],
                endpoint.get('field_mapping', {}),
                endpoint.get('response_format', 'auto')
            )
            
            # Add system/endpoint info to each customer
            for customer in customers:
                customer['source_system'] = f"{system.name} - {endpoint.get('endpoint_name', 'Unknown')}"
            
            all_customers.extend(customers)
    
    return all_customers
