import subprocess
import logging
import sys
import time

# Configure logging to both file and console
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler("pipeline_execution.log"),
        logging.StreamHandler(sys.stdout)
    ]
)

def run_step(script_path):
    """Execute a Python script step with timing and error handling."""
    logging.info(f"STARTING STEP: {script_path}")
    start_time = time.time()
    
    try:
        # Use same Python environment as orchestrator
        result = subprocess.run(
            [sys.executable, script_path], 
            check=True, 
            capture_output=True, 
            text=True,
            timeout=300  # 5-minute timeout per step
        )
        duration = round(time.time() - start_time, 2)
        logging.info(f"SUCCESS: {script_path} completed in {duration}s")
        if result.stdout:
            logging.debug(f"STDOUT: {result.stdout.strip()}")
        return True
        
    except subprocess.TimeoutExpired:
        logging.error(f"TIMEOUT: {script_path} exceeded 5 minutes")
        return False
    except subprocess.CalledProcessError as e:
        logging.error(f"FAILED: {script_path}")
        logging.error(f"Exit Code: {e.returncode}")
        logging.error(f"STDERR: {e.stderr}")
        logging.error(f"STDOUT: {e.stdout}")
        return False
    except FileNotFoundError:
        logging.error(f"SCRIPT NOT FOUND: {script_path}")
        return False

def main():
    """Main ETL pipeline orchestrator."""
    logging.info("=== E-COMMERCE ETL PIPELINE INITIALIZED ===")
    
    steps = [
        ("injest.py", "Data Ingestion"),
        ("cleaning.py", "Data Cleaning")
    ]
    
    for script_path, step_name in steps:
        if not run_step(script_path):
            logging.critical(f"Pipeline Halted: {step_name} failed.")
            sys.exit(1)
    
   #run data summarization step as get_summary.py is runnignn all the steps twice lookto fix it
    logging.info("=== PIPELINE EXECUTION COMPLETE ===")
    logging.info("Next steps: Query 'fact_sales_summary' table for analysis")

if __name__ == "__main__":
    main()
