import os
import sys
import logging
from colorama import init, Fore, Style

# Initialize colorama for colored terminal output
init(autoreset=True)

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger('MarocSafePipeline')

def print_banner():
    banner = f"""
{Fore.CYAN}{Style.BRIGHT}
================================================================
    MAROCSAFE - ROAD ACCIDENT PREVENTION & PREDICTION SYSTEM
    Full-Stack Data Science Pipeline Execution
================================================================
{Style.RESET_ALL}"""
    try:
        print(banner)
    except UnicodeEncodeError:
        print("MAROCSAFE Pipeline Execution")


def run_step(step_name, module_path, func_name=None, *args, **kwargs):
    print(f"\n{Fore.YELLOW}> {step_name}{Style.RESET_ALL}")
    try:
        # Dynamically import the module
        import importlib
        module = importlib.import_module(module_path)
        
        if func_name:
            # If a specific function is provided, run it
            func = getattr(module, func_name)
            return func(*args, **kwargs)
        else:
            # If no function is provided, we assume running the module as a script executes it
            # This is a bit hacky for modules designed to be run as __main__, 
            # so we'll just use os.system for simplicity if it's meant to be a standalone script.
            pass
            
    except ImportError as e:
        logger.error(f"Failed to import module {module_path}: {e}")
        logger.error(f"Please ensure all dependencies in requirements.txt are installed.")
        sys.exit(1)
    except Exception as e:
        logger.error(f"Error during {step_name}: {e}")
        sys.exit(1)

def main():
    print_banner()
    
    # 1. Data Generation
    print(f"\n{Fore.GREEN}=== PHASE 1: DATA ENGINEERING ==={Style.RESET_ALL}")
    
    # Import and run collector
    from src.data.collector import generate_accident_dataset, save_raw_dataset
    print(f"{Fore.YELLOW}> Generating Synthetic Moroccan Accident Dataset...{Style.RESET_ALL}")
    raw_df = generate_accident_dataset(n_records=15000)
    save_raw_dataset(raw_df)
    
    # Import and run cleaner
    from src.data.cleaner import clean_dataset, save_cleaned_data
    print(f"{Fore.YELLOW}> Cleaning and Validating Data...{Style.RESET_ALL}")
    cleaned_df = clean_dataset(raw_df)
    save_cleaned_data(cleaned_df)
    
    # Import and run processor
    from src.data.processor import process_dataset, save_processed_data
    print(f"{Fore.YELLOW}> Performing Feature Engineering...{Style.RESET_ALL}")
    processed_df = process_dataset(cleaned_df)
    save_processed_data(processed_df)

    # 2. Machine Learning
    print(f"\n{Fore.GREEN}=== PHASE 2: MACHINE LEARNING ==={Style.RESET_ALL}")
    from src.data.processor import prepare_ml_features, apply_smote
    from src.models.trainer import train_severity_models, save_models
    
    print(f"{Fore.YELLOW}> Preparing ML Features and applying SMOTE...{Style.RESET_ALL}")
    X, y, features = prepare_ml_features(processed_df)
    X_res, y_res = apply_smote(X, y)
    
    print(f"{Fore.YELLOW}> Training Classification Models (RF, XGBoost, LR)...{Style.RESET_ALL}")
    severity_models = train_severity_models(X_res, y_res)
    
    from src.models.trainer import train_hotspot_models, train_time_series_models
    print(f"{Fore.YELLOW}> Training Hotspot & Time Series Models...{Style.RESET_ALL}")
    hotspot_models = train_hotspot_models(processed_df)
    ts_models = train_time_series_models(processed_df)
    
    save_models(severity_models, hotspot_models, ts_models)

    # 3. Visualizations
    print(f"\n{Fore.GREEN}=== PHASE 3: VISUALIZATIONS & REPORTING ==={Style.RESET_ALL}")
    try:
        from src.visualization.charts import generate_all_charts
        from src.visualization.heatmaps import generate_all_heatmaps
        from src.visualization.maps import build_interactive_map
        
        # Get feature importance from Random Forest
        rf_importance = severity_models.get("random_forest", {}).get("metrics", {}).get("feature_importance")
        
        print(f"{Fore.YELLOW}> Generating Dashboard Charts...{Style.RESET_ALL}")
        generate_all_charts(processed_df, feature_importance=rf_importance)
        
        print(f"{Fore.YELLOW}> Generating Analytical Heatmaps...{Style.RESET_ALL}")
        generate_all_heatmaps(processed_df)
        
        print(f"{Fore.YELLOW}> Building Interactive Folium Map...{Style.RESET_ALL}")
        build_interactive_map(processed_df)
        
    except ImportError as e:
        print(f"{Fore.RED}Visualization generation failed (missing dependency: {e}). Skipping.{Style.RESET_ALL}")

    print(f"\n{Fore.CYAN}{Style.BRIGHT}*** PIPELINE EXECUTION COMPLETE ***{Style.RESET_ALL}")
    print(f"The MAROCSAFE backend is now primed. You can start the dashboard server with:")
    print(f"{Fore.GREEN}cd web/frontend && python -m http.server 8000{Style.RESET_ALL}")

if __name__ == "__main__":
    main()
