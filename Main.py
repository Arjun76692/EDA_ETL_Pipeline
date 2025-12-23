import subprocess
import logging
import sys
import time


logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler("pipeline_execution.log"),
        logging.StreamHandler(sys.stdout)
    ]
)

def run_step(script_path):
    
    logging.info(f"STARTING STEP: {script_path}")
    start_time = time.time()
    
    try:
        # sys.executable ensures it uses the same Python environment/packages
        result = subprocess.run(
            [sys.executable, script_path], 
            check=True, 
            capture_output=True, 
            text=True
        )
        duration = round(time.time() - start_time, 2)
        logging.info(f"SUCCESS: {script_path} completed in {duration} seconds.")
        return True
    except subprocess.CalledProcessError as e:
        logging.error(f"FAILED: {script_path} encountered an error.")
        logging.error(f"Error Message: {e.stderr}")
        return False

def main():
    logging.info("=== E-COMMERCE ETL PIPELINE INITIALIZED ===")
    
    #running injestion script to injest the data into db
    if not run_step("injest.py"):
        logging.critical("Pipeline Halted: Data Ingestion failed.")
        sys.exit(1)

    #refeences to the cleaning.py file and runs the sql script to get AND process and filter the results
    #need to optimize this for lesser run time
    if not run_step("cleaning.py"):
        logging.critical("Pipeline Halted: Data Cleaning failed.")
        sys.exit(1)

   ##just gathers basic summary from the sql (runs qeury again to get summary 
   #its better not to run this as it injests the data again into sql table
   #need to work on it
    # if not run_step("Get_summary.py"):
    #     logging.warning("Pipeline Finished with warnings: Summary generation failed.")
    
    logging.info("=== PIPELINE EXECUTION COMPLETE ===")

if __name__ == "__main__":
    main()
import subprocess
import logging
import sys
import time


logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler("pipeline_execution.log"),
        logging.StreamHandler(sys.stdout)
    ]
)

def run_step(script_path):
    
    logging.info(f"STARTING STEP: {script_path}")
    start_time = time.time()
    
    try:
        # sys.executable ensures it uses the same Python environment/packages
        result = subprocess.run(
            [sys.executable, script_path], 
            check=True, 
            capture_output=True, 
            text=True
        )
        duration = round(time.time() - start_time, 2)
        logging.info(f"SUCCESS: {script_path} completed in {duration} seconds.")
        return True
    except subprocess.CalledProcessError as e:
        logging.error(f"FAILED: {script_path} encountered an error.")
        logging.error(f"Error Message: {e.stderr}")
        return False

def main():
    logging.info("=== E-COMMERCE ETL PIPELINE INITIALIZED ===")
    
    #running injestion script to injest the data into db
    if not run_step("injest.py"):
        logging.critical("Pipeline Halted: Data Ingestion failed.")
        sys.exit(1)

    #refeences to the cleaning.py file and runs the sql script to get AND process and filter the results
    #need to optimize this for lesser run time
    if not run_step("cleaning.py"):
        logging.critical("Pipeline Halted: Data Cleaning failed.")
        sys.exit(1)

   ##just gathers basic summary from the sql (runs qeury again to get summary 
   #its better not to run this as it injests the data again into sql table
   #need to work on it
    # if not run_step("Get_summary.py"):
    #     logging.warning("Pipeline Finished with warnings: Summary generation failed.")
    
    logging.info("=== PIPELINE EXECUTION COMPLETE ===")

if __name__ == "__main__":
    main()