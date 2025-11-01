from selenium import webdriver
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.common.by import By
from selenium.common.exceptions import NoSuchElementException, ElementClickInterceptedException, TimeoutException
from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
import time
import re
import json

class EasyApplyLinkedin:

    def __init__(self, data):
        """Parameter initialization"""
        self.keywords = data['keywords']
        self.location = data['location']
        
        # Set up Chrome options
        options = webdriver.ChromeOptions()
        options.add_argument('--start-maximized')
        options.add_argument('--disable-notifications')
        
        # Initialize the Chrome driver with the latest syntax
        service = Service(ChromeDriverManager().install())
        self.driver = webdriver.Chrome(service=service, options=options)
        self.wait = WebDriverWait(self.driver, 10)

    def wait_for_login(self):
        """Wait for manual login to complete"""
        print("\n=== LinkedIn Login ===")
        print("1. The browser will open LinkedIn's login page")
        print("2. Please log in manually")
        print("3. The script will wait for you to complete the login")
        print("4. After successful login, the script will continue automatically")
        print("=====================\n")
        
        # Go to LinkedIn login page
        self.driver.get("https://www.linkedin.com/login")
        
        # Wait for the feed to load (indicates successful login)
        try:
            print("Waiting for login...")
            self.wait.until(EC.presence_of_element_located((By.CLASS_NAME, "feed-shared-update-v2")))
            print("Login successful! Continuing with job search...")
            return True
        except TimeoutException:
            print("Login timeout. Please try again.")
            return False

    def job_search(self):
        """This function goes to the 'Jobs' section and looks for all the jobs that matches the keywords and location"""
        try:
            print("\n=== Starting Job Search ===")
            # go to Jobs
            jobs_link = self.wait.until(EC.element_to_be_clickable((By.LINK_TEXT, 'Jobs')))
            jobs_link.click()
            time.sleep(2)

            # search based on keywords and location
            search_keywords = self.wait.until(EC.presence_of_element_located(
                (By.CSS_SELECTOR, "input[aria-label*='Search job titles']")))
            search_keywords.clear()
            search_keywords.send_keys(self.keywords)
            print(f"Searching for jobs with keywords: {self.keywords}")
            
            search_location = self.wait.until(EC.presence_of_element_located(
                (By.CSS_SELECTOR, "input[aria-label*='City, state, or zip code']")))
            search_location.clear()
            search_location.send_keys(self.location)
            print(f"Location: {self.location}")
            search_location.send_keys(Keys.RETURN)
            time.sleep(3)
            
            return True
        except Exception as e:
            print(f"Error during job search: {str(e)}")
            return False

    def filter(self):
        """This function filters all the job results by 'Easy Apply'"""
        try:
            print("\n=== Applying Easy Apply Filter ===")
            # select all filters, click on Easy Apply and apply the filter
            all_filters_button = self.wait.until(EC.element_to_be_clickable(
                (By.XPATH, "//button[contains(@aria-label, 'All filters')]")))
            all_filters_button.click()
            time.sleep(2)

            easy_apply_button = self.wait.until(EC.element_to_be_clickable(
                (By.XPATH, "//label[contains(text(), 'Easy Apply')]")))
            easy_apply_button.click()
            time.sleep(1)

            apply_filter_button = self.wait.until(EC.element_to_be_clickable(
                (By.XPATH, "//button[contains(@aria-label, 'Apply')]")))
            apply_filter_button.click()
            time.sleep(3)
            print("Easy Apply filter applied successfully")
            
            return True
        except Exception as e:
            print(f"Error during filtering: {str(e)}")
            return False

    def find_offers(self):
        """This function finds all the offers through all the pages result of the search and filter"""
        try:
            print("\n=== Finding Job Offers ===")
            # find the total amount of results
            total_results = self.wait.until(EC.presence_of_element_located(
                (By.CLASS_NAME, "jobs-search-results-list__subtitle")))
            total_results_int = int(re.sub(r'[^\d]', '', total_results.text))
            print(f"Found {total_results_int} jobs")

            # get results for the first page
            current_page = self.driver.current_url
            results = self.wait.until(EC.presence_of_all_elements_located(
                (By.CLASS_NAME, "jobs-search-results__list-item")))

            # for each job add, submits application if no questions asked
            for result in results:
                try:
                    hover = ActionChains(self.driver).move_to_element(result)
                    hover.perform()
                    titles = result.find_elements(By.CLASS_NAME, 'job-card-list__title')
                    for title in titles:
                        self.submit_apply(title)
                except Exception as e:
                    print(f"Error processing job card: {str(e)}")
                    continue

            # if there is more than one page, find the pages and apply to the results of each page
            if total_results_int > 24:
                time.sleep(2)

                # go through all available pages and job offers and apply
                for page_number in range(25, total_results_int + 25, 25):
                    try:
                        print(f"\nProcessing page {page_number//25 + 1}")
                        self.driver.get(current_page+'&start='+str(page_number))
                        time.sleep(2)
                        results_ext = self.wait.until(EC.presence_of_all_elements_located(
                            (By.CLASS_NAME, "jobs-search-results__list-item")))
                        
                        for result_ext in results_ext:
                            try:
                                hover_ext = ActionChains(self.driver).move_to_element(result_ext)
                                hover_ext.perform()
                                titles_ext = result_ext.find_elements(By.CLASS_NAME, 'job-card-list__title')
                                for title_ext in titles_ext:
                                    self.submit_apply(title_ext)
                            except Exception as e:
                                print(f"Error processing job card: {str(e)}")
                                continue
                    except Exception as e:
                        print(f"Error processing page {page_number}: {str(e)}")
                        continue
        except Exception as e:
            print(f"Error in find_offers: {str(e)}")

    def submit_apply(self, job_add):
        """This function submits the application for the job add found"""
        try:
            print('\nApplying to position:', job_add.text)
            job_add.click()
            time.sleep(2)
            
            # click on the easy apply button, skip if already applied to the position
            try:
                in_apply = self.wait.until(EC.element_to_be_clickable(
                    (By.XPATH, "//button[contains(@class, 'jobs-apply-button')]")))
                in_apply.click()
                time.sleep(2)
            except (NoSuchElementException, TimeoutException):
                print('Already applied to this job or no Easy Apply button, skipping...')
                return

            # try to submit if submit application is available
            try:
                submit = self.wait.until(EC.element_to_be_clickable(
                    (By.XPATH, "//button[contains(@aria-label, 'Submit application')]")))
                submit.click()
                print("Successfully applied!")
                time.sleep(2)
            except (NoSuchElementException, TimeoutException):
                print('Not a direct application, skipping...')
                try:
                    discard = self.wait.until(EC.element_to_be_clickable(
                        (By.XPATH, "//button[contains(@aria-label, 'Dismiss')]")))
                    discard.click()
                    time.sleep(1)
                    discard_confirm = self.wait.until(EC.element_to_be_clickable(
                        (By.XPATH, "//button[contains(@aria-label, 'Discard')]")))
                    discard_confirm.click()
                    time.sleep(1)
                except Exception as e:
                    print(f"Error discarding application: {str(e)}")

        except Exception as e:
            print(f"Error in submit_apply: {str(e)}")

    def close_session(self):
        """This function closes the actual session"""
        print('\n=== Session Summary ===')
        print('End of the session, see you later!')
        self.driver.quit()

    def apply(self):
        """Apply to job offers"""
        try:
            print("\n=== Starting LinkedIn Job Application Bot ===")
            self.driver.maximize_window()
            
            # Wait for manual login
            if not self.wait_for_login():
                return
            
            # Continue with automated process
            if self.job_search():
                if self.filter():
                    self.find_offers()
            
            self.close_session()
        except Exception as e:
            print(f"Error in main process: {str(e)}")
            self.close_session()

if __name__ == '__main__':
    # Load configuration
    with open('config.json') as config_file:
        data = json.load(config_file)

    bot = EasyApplyLinkedin(data)
    bot.apply()