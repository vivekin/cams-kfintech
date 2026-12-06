import csv
import time
import logging
import re
import sys
import requests
import base64
from PIL import Image
import io
import configparser
from datetime import date, datetime
from dateutil.relativedelta import relativedelta

from selenium import webdriver
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from ocrapi import solve_captcha

print(sys.argv)
record_type = sys.argv[1]
browser_type = sys.argv[2]
if record_type not in ["MFSD201","MFSD205","MFSD211","MFSD230","MFSD262"]:
    print(f"Invalid record type: {record_type}, must be one of ['MFSD201','MFSD205','MFSD211','MFSD230','MFSD262']")
    sys.exit(1)
if browser_type not in ["chrome", "firefox"]:
    print(f"Invalid browser type: {browser_type}, must be one of ['chrome', 'firefox']")
    sys.exit(1)


def download_MFSD201_report(config, pwd):
    wait_overlay()
    page = wait.until(EC.element_to_be_clickable((By.XPATH,"/html/body/div/div/div/div/div/ul/a[3]")))
    logging.info(f"Current page: {page.text}")
    # MFSD201 - Transaction Report
    procurement_tab = wait.until(EC.element_to_be_clickable((By.XPATH,"/html/body/div/div[2]/main/div/div[2]/div/div[3]/div[1]/div/div[1]")))
    procurement_tab.click()
    transaction_report = browser.find_element(By.XPATH,"//span[contains(@class,'MuiListItemText-primary') and text()='MFSD201 -Transaction Report']",)
    transaction_report.click()
    time.sleep(2)
    wait_overlay()
    page = browser.find_element(By.XPATH,"/html/body/div/main/div/div[2]/div/div/form/div[1]/div",)
    logging.info(f"Current page: {page.text}")
    logging.info("Filling mailback request form ...")
    # past_month_date = today - relativedelta(months=1)
    # past_month_date = past_month_date.strftime("%d/%m/%Y")
    # logging.info(f"past_month_date : {past_month_date}")
    funds_drpdwn = browser.find_element(By.XPATH,"/html/body/div/main/div/div[2]/div/div/form/div[3]/div[1]/div[1]/div/div",)
    funds_drpdwn.click()
    time.sleep(1)
    funds = browser.find_element(By.XPATH,"/html/body/div[2]/div[3]/ul/li/span[1]",)
    funds.click()
    time.sleep(1)
    webdriver.ActionChains(browser).send_keys(Keys.ESCAPE).perform()
    time.sleep(2)
    start_date = browser.find_element(By.XPATH,"/html/body/div/main/div/div[2]/div/div/form/div[3]/div[1]/div[2]/div/div[1]/div/div/input",)
    browser.execute_script("arguments[0].removeAttribute('readonly')", start_date)
    start_date.send_keys(Keys.CONTROL + 'a', Keys.BACKSPACE)
    time.sleep(1)
    start_date.send_keys(config['kfintech']['start_date'])
    end_date = browser.find_element(By.XPATH,"/html/body/div/main/div/div[2]/div/div/form/div[3]/div[1]/div[2]/div/div[2]/div/div/input",)
    browser.execute_script("arguments[0].removeAttribute('readonly')", end_date)
    end_date.send_keys(Keys.CONTROL + 'a', Keys.BACKSPACE)
    time.sleep(1)
    end_date.send_keys(config['kfintech']['end_date'])
    time.sleep(1)
    without_split = browser.find_element(By.XPATH,"/html/body/div/main/div/div[2]/div/div/form/div[3]/div[1]/div[3]/fieldset/div/div/div[2]/label/span[1]/input",)
    without_split.click()
    time.sleep(1)
    try:
        logging.info("email check")
        # fieldset = browser.find_element(By.CSS_SELECTOR, "fieldset.MuiFormControl-root.css-l0oyuh")
        # checkboxes = fieldset.find_elements(By.CSS_SELECTOR, "input.css-j8yymo[type='checkbox']")
        checkboxes = browser.find_elements(By.XPATH,"//fieldset[legend[normalize-space(.)='Email IDs']]//input[@type='checkbox']")
        for checkbox in checkboxes:
            logging.info(f"email : {checkbox}")
            time.sleep(1)
            if not checkbox.is_selected():
                checkbox.click()
    except Exception as e:
        logging.error(f"email error: {e}")
    
    time.sleep(1)
    excel_fmt = browser.find_element(By.XPATH,"/html/body/div/main/div/div[2]/div/div/form/div[3]/div[1]/div[5]/fieldset/div/div/div[1]/label/span[1]/input",)
    excel_fmt.click()
    time.sleep(1)
    extraction_pass = browser.find_element(By.XPATH,"/html/body/div/main/div/div[2]/div/div/form/div[3]/div[2]/div[2]/div/div[1]/div/div/div/input",)
    extraction_pass.send_keys(pwd)
    time.sleep(1)
    extraction_pass_confirm = browser.find_element(By.XPATH,"/html/body/div/main/div/div[2]/div/div/form/div[3]/div[2]/div[2]/div/div[2]/div/div/div/input",)
    extraction_pass_confirm.send_keys(pwd)
    time.sleep(1)
    submit = browser.find_element(By.XPATH,"/html/body/div/main/div/div[2]/div/div/form/div[4]/button[1]",)
    submit.click()
    wait_overlay()
    logging.info("Mailback request submitted")
    time.sleep(4)
    try:
        page = browser.find_element(By.XPATH,"/html/body/div/main/div/div[2]/div/div/form/div[1]/div/div",)
        logging.info(f"Current page: {page.text}")
        submit_response = browser.find_element(By.XPATH,"/html/body/div/main/div/div[2]/div/div/form/div[2]/div[1]/p[1]",)
        logging.info(f"Mailback request submit response: {submit_response.text}")
        return submit_response.text
    except Exception as e:
        logging.error(f"Could not fetch Mailback request submit response: {e}")
        return None


def download_MFSD205_report(config, pwd):
    wait_overlay()
    page = browser.find_element(By.XPATH,"/html/body/div/div/div/div/div/ul/a[3]",)
    logging.info(f"Current page: {page.text}")
    # MFSD205 - Brokerage Report
    brokerage_tab = browser.find_element(By.XPATH,"/html/body/div/div[2]/main/div/div[2]/div/div[3]/div[1]/div/div[2]",)
    brokerage_tab.click()
    wait_overlay()
    brokerage_report = browser.find_element(By.XPATH,"//span[contains(@class,'MuiListItemText-primary') and text()='MFSD205 - Brokerage Reports']",)
    brokerage_report.click()
    time.sleep(2)
    wait_overlay()
    page = browser.find_element(By.XPATH,"/html/body/div/main/div/div[2]/div/div/div[1]/div",)
    logging.info(f"Current page: {page.text}")
    logging.info("Filling mailback request form ...")
    # past_month_date = today - relativedelta(months=1)
    # past_month_date = past_month_date.strftime("%d/%m/%Y")
    # logging.info(f"past_month_date : {past_month_date}")
    
    st_month = browser.find_element(By.XPATH, "/html/body/div/main/div/div[2]/div/div/form/div[2]/div[1]/div[2]/div[1]/div/input")
    browser.execute_script("arguments[0].removeAttribute('readonly')", st_month)
    st_month.send_keys(Keys.CONTROL + 'a', Keys.BACKSPACE)
    st_month.send_keys(config['kfintech']['start_month'])
    time.sleep(0.5)
    en_month= browser.find_element(By.XPATH, "/html/body/div/main/div/div[2]/div/div/form/div[2]/div[1]/div[2]/div[2]/div/input")
    browser.execute_script("arguments[0].removeAttribute('readonly')", en_month)
    en_month.send_keys(Keys.CONTROL + 'a', Keys.BACKSPACE)
    en_month.send_keys(config['kfintech']['end_month'])
    # time.sleep(0.5)
    # adhoc = browser.find_element(By.XPATH,"/html/body/div/main/div/div[2]/div/div/form/div[2]/div[1]/div[3]/fieldset/div/label/span[1]/input",)
    # adhoc.click()
    time.sleep(0.5)
    csv_sel = browser.find_element(By.XPATH,"/html/body/div/main/div/div[2]/div/div/form/div[2]/div[1]/div[4]/fieldset/div/div/div[1]/label/span[1]/input",)
    csv_sel.click()
    
    try:
        logging.info("email check")
        # fieldset = browser.find_element(By.CSS_SELECTOR, "fieldset.MuiFormControl-root.css-l0oyuh")
        # checkboxes = fieldset.find_elements(By.CSS_SELECTOR, "input.css-j8yymo[type='checkbox']")
        checkboxes = browser.find_elements(By.XPATH,"//fieldset[legend[normalize-space(.)='I want this Report for :']]//input[@type='checkbox']")
        for checkbox in checkboxes:
            logging.info(f"email : {checkbox}")
            time.sleep(1)
            if not checkbox.is_selected():
                checkbox.click()
    except Exception as e:
        logging.error(f"email error: {e}")
    
    time.sleep(1)
    extraction_pass = browser.find_element(By.XPATH,"/html/body/div/main/div/div[2]/div/div/form/div[2]/div[2]/div[2]/div/div[1]/div/div/div/input",)
    extraction_pass.send_keys(pwd)
    time.sleep(1)
    extraction_pass_confirm = browser.find_element(By.XPATH,"/html/body/div/main/div/div[2]/div/div/form/div[2]/div[2]/div[2]/div/div[2]/div/div/div/input",)
    extraction_pass_confirm.send_keys(pwd)
    time.sleep(1)
    
    funds_drpdwn = browser.find_element(By.XPATH,"/html/body/div/main/div/div[2]/div/div/form/div[2]/div[1]/div[1]/div[1]/div/div",)
    funds_drpdwn.click()
    time.sleep(1)
    funds = browser.find_element(By.XPATH,"/html/body/div[2]/div[3]/ul/li/span[1]",)
    funds.click()
    time.sleep(1)
    webdriver.ActionChains(browser).send_keys(Keys.ESCAPE).perform()
    wait_overlay()
    time.sleep(7)
    
    schemes_drpdwn = wait.until(EC.element_to_be_clickable((By.XPATH,"/html/body/div/main/div/div[2]/div/div/form/div[2]/div[1]/div[1]/div[2]/div/div")))
    schemes_drpdwn.click()
    time.sleep(1)
    schemes = browser.find_element(By.XPATH,"/html/body/div[2]/div[3]/ul/li/span[1]",)
    schemes.click()
    time.sleep(1)
    webdriver.ActionChains(browser).send_keys(Keys.ESCAPE).perform()
    wait_overlay()
    time.sleep(2)
    
    brokerage_drpdwn = wait.until(EC.element_to_be_clickable((By.XPATH,"/html/body/div/main/div/div[2]/div/div/form/div[2]/div[1]/div[1]/div[3]/div/div")))
    brokerage_drpdwn.click()
    time.sleep(1)
    brokerage_type = browser.find_element(By.XPATH,"/html/body/div[2]/div[3]/ul/li/span[1]",)
    brokerage_type.click()
    time.sleep(1)
    webdriver.ActionChains(browser).send_keys(Keys.ESCAPE).perform()
    wait_overlay()
    time.sleep(7)
    
    brokerage_sub_drpdwn = wait.until(EC.element_to_be_clickable((By.XPATH,"/html/body/div/main/div/div[2]/div/div/form/div[2]/div[1]/div[1]/div[4]/div/div")))
    brokerage_sub_drpdwn.click()
    time.sleep(1)
    brokerage_subtype = browser.find_element(By.XPATH,"/html/body/div[2]/div[3]/ul/li/span[1]",)
    brokerage_subtype.click()
    time.sleep(1)
    webdriver.ActionChains(browser).send_keys(Keys.ESCAPE).perform()
    wait_overlay()
    time.sleep(2)
    
    submit = wait.until(EC.element_to_be_clickable((By.XPATH,"/html/body/div/main/div/div[2]/div/div/form/div[3]/button[1]")))
    submit.click()
    wait_overlay()
    logging.info("Mailback request submitted")
    time.sleep(4)
    try:
        page = browser.find_element(By.XPATH,"/html/body/div/main/div/div[2]/div/div/div[1]/div",)
        logging.info(f"Current page: {page.text}")
        submit_response = browser.find_element(By.XPATH,"/html/body/div/main/div/div[2]/div/div/div[2]/p",)
        logging.info(f"Mailback request submit response: {submit_response.text}")
        return submit_response.text
    except Exception as e:
        logging.error(f"Could not fetch Mailback request submit response: {e}")
        return None


def download_MFSD211_report(config, pwd):
    wait_overlay()
    page = wait.until(EC.element_to_be_clickable((By.XPATH,"/html/body/div/div/div/div/div/ul/a[3]")))
    logging.info(f"Current page: {page.text}")
    # MFSD211-Investor Master Information
    procurement_tab = wait.until(EC.element_to_be_clickable((By.XPATH,"/html/body/div/div[2]/main/div/div[2]/div/div[3]/div[1]/div/div[1]")))
    procurement_tab.click()
    transaction_report = browser.find_element(By.XPATH,"//span[contains(@class,'MuiListItemText-primary') and text()='MFSD211-Investor Master Information']",)
    transaction_report.click()
    time.sleep(2)
    wait_overlay()
    page = browser.find_element(By.XPATH,"/html/body/div/main/div/div[2]/div/div/div[1]/div[1]/div/h3",)
    logging.info(f"Current page: {page.text}")
    logging.info("Filling mailback request form ...")
    # past_month_date = today - relativedelta(months=1)
    # past_month_date = past_month_date.strftime("%d/%m/%Y")
    # logging.info(f"past_month_date : {past_month_date}")
    funds_drpdwn = browser.find_element(By.XPATH,"/html/body/div/main/div/div[2]/div/div/form/div/div/div[1]/div[1]/div/div/div",)
    funds_drpdwn.click()
    time.sleep(1)
    funds = browser.find_element(By.XPATH,"/html/body/div[2]/div[3]/ul/li/span[1]",)
    funds.click()
    time.sleep(1)
    webdriver.ActionChains(browser).send_keys(Keys.ESCAPE).perform()
    time.sleep(2)
    start_date = browser.find_element(By.XPATH,"/html/body/div/main/div/div[2]/div/div/form/div/div/div[1]/div[2]/div/div[1]/div/div/input",)
    browser.execute_script("arguments[0].removeAttribute('readonly')", start_date)
    start_date.send_keys(Keys.CONTROL + 'a', Keys.BACKSPACE)
    time.sleep(1)
    start_date.send_keys('01/01/1994')
    # end_date = browser.find_element(By.XPATH,"/html/body/div/main/div/div[2]/div/div/form/div/div/div[1]/div[2]/div/div[2]/div/div/input",)
    # browser.execute_script("arguments[0].removeAttribute('readonly')", end_date)
    # end_date.send_keys(Keys.CONTROL + 'a', Keys.BACKSPACE)
    # time.sleep(1)
    # end_date.send_keys(config['kfintech']['end_date'])
    time.sleep(1)
    csv_sel = browser.find_element(By.XPATH,"/html/body/div/main/div/div[2]/div/div/form/div/div/div[1]/div[3]/div/fieldset/div/div/div[1]/label/span[1]/input",)
    csv_sel.click()
    time.sleep(1)
    try:
        logging.info("email check")
        # fieldset = browser.find_element(By.CSS_SELECTOR, "fieldset.MuiFormControl-root.css-l0oyuh")
        # checkboxes = fieldset.find_elements(By.CSS_SELECTOR, "input.css-j8yymo[type='checkbox']")
        checkboxes = browser.find_elements(By.XPATH,"//fieldset[legend[normalize-space(.)='I Want this Report for']]//input[@type='checkbox']")
        for checkbox in checkboxes:
            logging.info(f"email : {checkbox}")
            time.sleep(1)
            if not checkbox.is_selected():
                checkbox.click()
    except Exception as e:
        logging.error(f"email error: {e}")

    time.sleep(1)
    extraction_pass = browser.find_element(By.XPATH,"/html/body/div/main/div/div[2]/div/div/form/div/div/div[2]/div[2]/div/div[1]/div/div/div/input",)
    extraction_pass.send_keys(pwd)
    time.sleep(1)
    extraction_pass_confirm = browser.find_element(By.XPATH,"/html/body/div/main/div/div[2]/div/div/form/div/div/div[2]/div[2]/div/div[2]/div/div/div/input",)
    extraction_pass_confirm.send_keys(pwd)
    time.sleep(1)
    submit = browser.find_element(By.XPATH,"/html/body/div/main/div/div[2]/div/div/form/div/div/div[3]/div/button[1]",)
    submit.click()
    wait_overlay()
    logging.info("Mailback request submitted")
    time.sleep(4)
    try:
        page = browser.find_element(By.XPATH,"/html/body/div/main/div/div[2]/div/div/div[1]/div[1]/div/h3",)
        logging.info(f"Current page: {page.text}")
        submit_response = browser.find_element(By.XPATH,"/html/body/div/main/div/div[2]/div/div/div[2]/p",)
        logging.info(f"Mailback request submit response: {submit_response.text}")
        return submit_response.text
    except Exception as e:
        logging.error(f"Could not fetch Mailback request submit response: {e}")
        return None


def download_MFSD230_report(config, pwd):
    page = browser.find_element(By.XPATH,"/html/body/div/div/div/div/div/ul/a[3]",)
    logging.info(f"Current page: {page.text}")
    # MFSD230 - SIP/STP Report 
    sipstp_tab = browser.find_element(By.XPATH,"/html/body/div/div[2]/main/div/div[2]/div/div[3]/div[1]/div/div[3]",)
    sipstp_tab.click()
    sipstp_report = browser.find_element(By.XPATH,"//span[contains(@class,'MuiListItemText-primary') and text()='MFSD230-SIP/STP Report']",)
    sipstp_report.click()
    time.sleep(2)
    page = browser.find_element(By.XPATH,"/html/body/div/main/div/div[2]/div/div/div[1]",)
    logging.info(f"Current page: {page.text}")
    logging.info("Filling mailback request form ...")
    # past_month_date = today - relativedelta(months=1)
    # past_month_date = past_month_date.strftime("%d/%m/%Y")
    # logging.info(f"past_month_date : {past_month_date}")
    funds_drpdwn = browser.find_element(By.XPATH,"/html/body/div/main/div/div[2]/div/div/form/div/div/div[1]/div/div[1]/div/div/div",)
    funds_drpdwn.click()
    time.sleep(1)
    funds = browser.find_element(By.XPATH,"/html/body/div[2]/div[3]/ul/li/span[1]",)
    funds.click()
    time.sleep(1)
    webdriver.ActionChains(browser).send_keys(Keys.ESCAPE).perform()
    time.sleep(4)

    st_date = browser.find_element(By.XPATH, "/html/body/div/main/div/div[2]/div/div/form/div/div/div[1]/div/div[2]/div/div/div/div[1]/div/div/input")
    st_date.send_keys(Keys.CONTROL + 'a', Keys.BACKSPACE)
    st_date.send_keys(config['kfintech']['start_date'])
    time.sleep(0.5)
    en_date = browser.find_element(By.XPATH, "/html/body/div/main/div/div[2]/div/div/form/div/div/div[1]/div/div[2]/div/div/div/div[2]/div/div/input")
    en_date.send_keys(Keys.CONTROL + 'a', Keys.BACKSPACE)
    en_date.send_keys(config['kfintech']['end_date'])
    time.sleep(1)

    try:
        logging.info("email check")
        # fieldset = browser.find_element(By.CSS_SELECTOR, "fieldset.MuiFormControl-root.css-1oz7uu7")
        # checkboxes = fieldset.find_elements(By.CSS_SELECTOR, "input.css-j8yymo[type='checkbox']")
        checkboxes = browser.find_elements(By.XPATH,"//fieldset[legend[normalize-space(.)='I want this Report for']]//input[@type='checkbox']")
        for checkbox in checkboxes:
            logging.info(f"email : {checkbox}")
            time.sleep(1)
            if not checkbox.is_selected():
                checkbox.click()
    except Exception as e:
        logging.error(f"email error: {e}")

    time.sleep(1)
    excel_fmt = browser.find_element(By.XPATH,"/html/body/div/main/div/div[2]/div/div/form/div/div/div[1]/div/div[3]/div/fieldset/div/div/div[1]/label/span[1]/input",)
    excel_fmt.click()
    time.sleep(1)
    extraction_pass = browser.find_element(By.XPATH,"/html/body/div/main/div/div[2]/div/div/form/div/div/div[2]/div/div[2]/div/div[1]/div/div/div/input",)
    extraction_pass.send_keys(pwd)
    time.sleep(1)
    extraction_pass_confirm = browser.find_element(By.XPATH,"/html/body/div/main/div/div[2]/div/div/form/div/div/div[2]/div/div[2]/div/div[2]/div/div/div/input",)
    extraction_pass_confirm.send_keys(pwd)
    time.sleep(1)
    submit = browser.find_element(By.XPATH,"/html/body/div/main/div/div[2]/div/div/form/div/div/div[3]/div/button[1]",)
    submit.click()
    logging.info("Mailback request submitted")
    time.sleep(4)
    try:
        page = browser.find_element(By.XPATH,"/html/body/div/main/div/div[2]/div/div/div[1]",)
        logging.info(f"Current page: {page.text}")
        submit_response = browser.find_element(By.XPATH,"/html/body/div/main/div/div[2]/div/div/div[2]/p",)
        logging.info(f"Mailback request submit response: {submit_response.text}")
        return submit_response.text
    except Exception as e:
        logging.error(f"Could not fetch Mailback request submit response: {e}")
        return None


def download_MFSD262_report(config, pwd):
    page = browser.find_element(By.XPATH,"/html/body/div/div/div/div/div/ul/a[3]",)
    logging.info(f"Current page: {page.text}")
    # MFSD262 - PAN Level KYC Report
    # special_tab = browser.find_element(By.XPATH,"/html/body/div/div[2]/main/div/div[2]/div/div[3]/div[1]/div/div[6]",)
    special_tab = WebDriverWait(browser, 3).until(EC.presence_of_element_located((By.XPATH, "/html/body/div/div[2]/main/div/div[2]/div/div[3]/div[1]/div/div[6]")))
    special_tab.click()
    pan_level_report = browser.find_element(By.XPATH,"//span[contains(@class,'MuiListItemText-primary') and text()='MFSD262-PAN Level KYC Report']",)
    pan_level_report.click()
    time.sleep(2)
    page = browser.find_element(By.XPATH,"/html/body/div/main/div/div[2]/div/div/div[1]",)
    logging.info(f"Current page: {page.text}")
    logging.info("Filling mailback request form ...")
    # past_month_date = today - relativedelta(months=1)
    # past_month_date = past_month_date.strftime("%d/%m/%Y")
    # logging.info(f"past_month_date : {past_month_date}")
    # funds_drpdwn = browser.find_element(By.XPATH,"/html/body/div/main/div/div[2]/div/div/form/div/div/div[1]/div[2]/div/div/div",)
    funds_drpdwn=WebDriverWait(browser, 3).until(EC.element_to_be_clickable((By.XPATH, "//div[@aria-labelledby='funds-label']")))
    funds_drpdwn.click()
    time.sleep(1)
    funds = browser.find_element(By.XPATH,"/html/body/div[2]/div[3]/ul/li/span[1]",)
    funds.click()
    time.sleep(1)
    webdriver.ActionChains(browser).send_keys(Keys.ESCAPE).perform()
    time.sleep(4)

    try:
        logging.info("email check")
        # fieldset = browser.find_element(By.CSS_SELECTOR, "fieldset.MuiFormControl-root.css-1oz7uu7")
        # checkboxes = fieldset.find_elements(By.CSS_SELECTOR, "input.css-j8yymo[type='checkbox']")
        # checkboxes = browser.find_elements(By.CSS_SELECTOR,"fieldset.MuiFormControl-root.css-1oz7uu7 input.css-j8yymo[type='checkbox']")
        checkboxes = browser.find_elements(By.XPATH,"//fieldset[legend[normalize-space(.)='I want this Report for']]//input[@type='checkbox']")
        for checkbox in checkboxes:
            logging.info(f"email : {checkbox}")
            time.sleep(1)
            if not checkbox.is_selected():
                checkbox.click()
    except Exception as e:
        logging.error(f"email error: {e}")

    time.sleep(1)
    # excel_fmt = browser.find_element(By.XPATH,"/html/body/div/main/div/div[2]/div/div/form/div/div/div[1]/div[3]/div/fieldset/div/div/div[1]/label/span[1]/input",)
    excel_fmt=browser.find_element(By.XPATH,"//span[contains(@class,'MuiFormControlLabel-label') and text()='CSV']/ancestor::label",)
    excel_fmt.click()
    time.sleep(1)
    extraction_pass = browser.find_element(By.XPATH,"/html/body/div/main/div/div[2]/div/div/form/div/div/div[2]/div/div[2]/div/div[1]/div/div/div/input",)
    extraction_pass.send_keys(pwd)
    time.sleep(1)
    extraction_pass_confirm = browser.find_element(By.XPATH,"/html/body/div/main/div/div[2]/div/div/form/div/div/div[2]/div/div[2]/div/div[2]/div/div/div/input",)
    extraction_pass_confirm.send_keys(pwd)
    time.sleep(1)
    submit = browser.find_element(By.XPATH,"/html/body/div/main/div/div[2]/div/div/form/div/div/div[3]/div/button[1]",)
    submit.click()
    logging.info("Mailback request submitted")
    time.sleep(4)
    try:
        page = browser.find_element(By.XPATH,"/html/body/div/main/div/div[2]/div/div/div[1]",)
        logging.info(f"Current page: {page.text}")
        submit_response = browser.find_element(By.XPATH,"/html/body/div/main/div/div[2]/div/div/div[2]/p",)
        logging.info(f"Mailback request submit response: {submit_response.text}")
        return submit_response.text
    except Exception as e:
        logging.error(f"Could not fetch Mailback request submit response: {e}")
        return None

def get_captcha_text() -> str:
    state = browser.execute_script("""
        () => {
            const canvas = document.querySelector("canvas");
            const fiberKey = Object.keys(canvas).find(
                k => k.startsWith("__reactFiber$")
            );
            let fiber = canvas[fiberKey];
            while (fiber) {
                let hook = fiber.memoizedState;
                while (hook) {
                    if (
                        hook.queue &&
                        hook.queue.lastRenderedState !== undefined
                    ) {
                        return hook.queue.lastRenderedState;
                    }
                    hook = hook.next;
                }
                fiber = fiber.return;
            }
            return null;
        }
    """)
    return state

print("Script running ...")

# get configs
print("Fetching configs ...")
config = configparser.ConfigParser()
config.read('config.ini')

# Configure the logger
datetime_object = datetime.now()
formatted_datetime = datetime_object.strftime("%Y_%m_%dT%H_%M_%S")
logging.basicConfig(
    filename=f"selenium_kfintech_report_{record_type}_{browser_type}_{formatted_datetime}.log",  # Specify the log file name
    level=logging.INFO,  # Set the logging level to INFO
    format="%(asctime)s - %(levelname)s - %(message)s",  # Define the log message format
)

start_time = time.perf_counter()
logging.info(f"START - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} - v1.1")
logging.info(f"Arguments - browser_type: {browser_type}, record_type: {record_type}")
logging.info(f"- using Selenium -")

today = date.today()
logging.info(f"Today's date: {formatted_datetime}")
logging.info(f"[config.ini] start_date: {config['kfintech']['start_date']}")
logging.info(f"[config.ini] end_date: {config['kfintech']['end_date']}")
logging.info(f"[config.ini] start_month: {config['kfintech']['start_month']}")
logging.info(f"[config.ini] end_month: {config['kfintech']['end_month']}")
status={}

# Fetching kfintech user list
logging.info("Fetching kfintech user list ...\n")
userlist = []
with open("kfintech_users.csv", newline="") as csvfile:
    userreader = csv.reader(csvfile, delimiter=",")
    for row in userreader:
        userlist.append((row[0], row[1], row[2]))
        status[row[0]]='-'
# print(userlist)

browser = None
# Creating an instance webdriver
browser = webdriver.Firefox() if browser_type=="firefox" else webdriver.Chrome()
wait = WebDriverWait(browser, 10)

user_count = len(userlist)
handlers = {
    "MFSD201": download_MFSD201_report,
    "MFSD205": download_MFSD205_report,
    "MFSD211": download_MFSD211_report,
    "MFSD230": download_MFSD230_report,
    "MFSD262": download_MFSD262_report,
}
# Process each user
for user in userlist:
    logging.info(f"Processing {userlist.index(user)+1} of {user_count} users ...")
    print(f"Processing {userlist.index(user)+1} of {user_count} users ...")
    try:
        logging.info(f"Processing user {user[0]} ...")
        browser.get("https://dss.kfintech.com/dssweb/")

        time.sleep(1)
        page = browser.find_element(By.XPATH, "/html/body/div/div[2]/div[1]/div[2]/div/h5")
        logging.info(f"Current page: {page.text}")
        loggedin=False
        attempt=0

        while(loggedin==False):
            attempt+=1
            if attempt > 10:
                logging.error(f"Max login attempts reached for user {user[0]}")
                break
            time.sleep(0.5)
            userlogin_name = browser.find_element(By.XPATH,"/html/body/div/div[2]/div[1]/div[2]/div/form/div/div/div[1]/div/input",)
            userlogin_name.send_keys(Keys.CONTROL + 'a', Keys.BACKSPACE)
            userlogin_name.send_keys(user[0])
            userlogin_pass = browser.find_element(By.XPATH,"/html/body/div/div[2]/div[1]/div[2]/div/form/div/div/div[2]/div/input",)
            userlogin_pass.send_keys(Keys.CONTROL + 'a', Keys.BACKSPACE)
            userlogin_pass.send_keys(user[1])
            time.sleep(1)
            # captcha_img = browser.find_element(By.XPATH, "/html/body/div/div[2]/div[1]/div[2]/div/form/div/div/div[3]/div[2]/div/div/canvas")
            # # Get the canvas image as a Base64 string via JavaScript
            # canvas_base64 = browser.execute_script("""
            #     var canvas = arguments[0];
            #     return canvas.toDataURL('image/png').substring(22);
            # """, captcha_img)
            
            # # Convert Base64 to image
            # canvas_png = base64.b64decode(canvas_base64)
            # image = Image.open(io.BytesIO(canvas_png))
            # image.save("temp_captcha.png")
            # captcha_text = solve_captcha("temp_captcha.png")
            captcha_text = get_captcha_text()
            time.sleep(1)
            captcha_input = browser.find_element(By.XPATH,"/html/body/div/div[2]/div[1]/div[2]/div/form/div/div/div[3]/div[1]/div/input",)
            # captcha_input.send_keys(Keys.CONTROL + 'a', Keys.BACKSPACE)
            if captcha_text== "" or captcha_text is None:
                captcha_text='empty'
            captcha_input.send_keys(captcha_text)
            time.sleep(0.5)
            signin = browser.find_element(By.XPATH, "/html/body/div/div[2]/div[1]/div[2]/div/form/div/button")
            signin.click()
            time.sleep(1)
            try:
                # Wait briefly for captcha error toast
                toast = WebDriverWait(browser, 3).until(EC.visibility_of_element_located((By.CSS_SELECTOR, ".MuiSnackbar-root")))
                logging.info(toast.text)
                # logging.info("Wrong captcha, retrying...")
                loggedin=False
            except Exception:
                logging.info("No error toast, login likely succeeded!")
                loggedin=True

            try:
                # toast = WebDriverWait(browser, 1).until(EC.presence_of_element_located((By.XPATH, "/html/body/div[2]/div[3]/div")))
                toast = WebDriverWait(browser, 1).until(EC.visibility_of_element_located((By.CSS_SELECTOR, "div.MuiPaper-root")))
                pwdtoast = browser.find_element(By.XPATH, "/html/body/div[2]/div[3]/div/h2/button")
                pwdtoast.click()
                logging.info("Closed password expired toast...")
            except Exception:
                logging.info("No password toast")
   
        if not loggedin:
            continue

        time.sleep(7)
        # popup = browser.find_element(By.XPATH, "/html/body/div[2]/div[3]/div/h2/button")
        # popup.click()
        # time.sleep(2)
        def wait_overlay():
            try:
                # wait.until(EC.invisibility_of_element_located((By.CSS_SELECTOR, "ul.MuiMenu-list")))
                time.sleep(2)
                wait.until(EC.invisibility_of_element_located((By.CSS_SELECTOR, "div.MuiBox-root.css-rg1czi")))
                time.sleep(1)
            except Exception as e:
                logging.error(f"wait_overlay error: {e}")

        webdriver.ActionChains(browser).send_keys(Keys.ESCAPE).perform()
        time.sleep(2)
        page = browser.find_element(By.XPATH, "/html/body/div/div/div/div/div/ul/a[1]")
        logging.info(f"Current page: {page.text}")
        mailback = browser.find_element(By.XPATH, "/html/body/div/div/div/div/div/ul/a[3]")
        mailback.click()
        time.sleep(2)
        ################################

        result = handlers[record_type](config, user[2])
        if result:
            kf=re.search(r"reference number (\w+)", result)
            if kf:
                status[user[0]]=kf.group(1)

        ################################
        user_drpdwn = browser.find_element(By.XPATH, "/html/body/div/div/header/div/div[3]/div[2]/div[3]")
        time.sleep(2)
        user_drpdwn.click()
        logout = browser.find_element(By.XPATH, "/html/body/div[2]/div[3]/ul/a[8]")
        time.sleep(1)
        logout.click()
        time.sleep(1)

        logging.info(f"Processed user {user[0]}.\n")
    except Exception as e:
        logging.error(f"Error processing user {user[0]}: {e}\n")

if browser is not None:
    try:
        # closing the browser
        browser.delete_all_cookies()
        # browser.close()
        browser.quit()
    except Exception:
        logging.exception("Could not close browser")
logging.info(f"END - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
end_time = time.perf_counter()
elapsed_time = end_time - start_time
logging.info(f"Execution time: {elapsed_time:.2f} seconds\n")
logging.info("############## SUMMARY ##############")
for i in status.keys():
    logging.info(f"{i}: {status[i]}")
logging.info("#####################################")
print("Script exiting ...")
