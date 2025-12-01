import os
import importlib

def _get_credentials(workspace, provider_name):
    # This remains unchanged, reading from config file only.
    config = workspace.config
    creds = config.get('credentials', {}).get(provider_name)
    return creds if creds is not None else {}

def _instantiate_provider(provider_name, credentials, proxy=None):

    """Dynamically imports and instantiates a provider class."""

    try:

        module_name = f"ccli.core.providers.{provider_name}"

        class_name = "".join(word.capitalize() for word in provider_name.split('_')) + "Provider"

        

        print(f"Factory: Trying to load module {module_name} and class {class_name}") # Debug print

        provider_module = importlib.import_module(module_name)

        provider_class = getattr(provider_module, class_name)

        

        print(f"Factory: Instantiating {class_name} with creds: {credentials} and proxy: {proxy}") # Debug print

        # Pass proxy to the constructor if it exists

        return provider_class(**credentials, proxy=proxy)

    except (ImportError, AttributeError) as e:

        raise ImportError(f"Could not load provider '{class_name}' from module '{module_name}': {e}")

    except Exception as e:

        raise RuntimeError(f"Failed to instantiate provider '{provider_name}': {e}")



def get_provider(workspace, security_type, category, provider_override=None):
    """
    Initializes and returns a data provider based on the nested configuration,
    allowing for a command-line override.
    """
    config = workspace.config
    proxy = config.get('network', {}).get('proxy')
    
    category_config = config.get('data_sources', {})\
                            .get(security_type, {})\
                            .get(category)
    
    if not category_config or not isinstance(category_config, dict):
        raise ValueError(f"Invalid or missing configuration for '{security_type}.{category}'")

    available_providers = category_config.get('available', [])
    default_provider = category_config.get('default')

    provider_to_use = provider_override if provider_override else default_provider

    if not provider_to_use:
        raise ValueError(f"No default provider set for '{security_type}.{category}' and no override was given.")

    if provider_to_use not in available_providers:
        raise ValueError(f"Provider '{provider_to_use}' is not listed as available for '{security_type}.{category}'. "
                         f"Available providers are: {available_providers}")

    credentials = _get_credentials(workspace, provider_to_use)
    return _instantiate_provider(provider_to_use, credentials, proxy=proxy)


def get_trading_provider(workspace, account_name):
    """
    Initializes and returns a trading provider for a specific account.
    """
    config = workspace.config
    proxy = config.get('network', {}).get('proxy')
    
    venue = next((v for v in config.get('trading_venues', []) if v.get('name') == account_name), None)
    
    if not venue:
        raise ValueError(f"Trading venue '{account_name}' not found in configuration.")

    platform_name = venue.get('platform')
    if not platform_name:
        raise ValueError(f"Trading venue '{account_name}' does not specify a platform.")

    credentials = _get_credentials(workspace, platform_name)
    return _instantiate_provider(platform_name, credentials, proxy=proxy)
