#import requests
import os
from pathlib import Path

#from requests_html import HTMLSession
#from bs4 import BeautifulSoup

# This one is a bit of a tryout im not sure what the best way of doing this is 
# and if this will always properly work

# Edit I give up its 3am all roads seem to lead towards having chromium auto install and i want to keep this lightweight withouth this type of things

class WebManager:
    def __init__(self, config_manager):
        self.config = config_manager
        
    # def get_mod_version_from_gamebanana(self, mod_url):
    #     '''Function to get mod version from the GameBanana page'''
    #     response = requests.get(mod_url)
        
    #     if response.status_code != 200:
    #         raise Exception(f"Failed to fetch the mod page, status code {response.status_code}")
    #     soup = BeautifulSoup(response.text, 'html.parser')
    #     with open("raw_html_output.txt", "w", encoding="utf-8") as file:
    #         file.write(soup.prettify())
        
    #     try:
    #         # Finding the right version text in the FileName span
    #         version_tag = soup.find("span", class_="FileName")
            
    #         # If we found the span, extract the version text
    #         if version_tag:
    #             version = version_tag.get_text(strip=True)
    #             return version
    #         else:
    #             raise Exception("Version not found in the expected location")

    #     except Exception as e:
    #         print(f"Error while extracting version: {e}")
    #         return None
    
    # def check_for_update(self, local_version, mod_url):
    #     '''Function to compare the local mod version with the website version'''
    #     try:
    #         web_version = self.get_mod_version_from_gamebanana(mod_url)
    #         # TODO: remove
    #         print(f"Local version: {local_version}")
    #         print(f"Web version: {web_version}")
            
    #         if local_version != web_version:
    #             return True, local_version, web_version  # Update is available
    #         else:
    #             return False, local_version, web_version  # No update
    #     except Exception as e:
    #         print(f"Error: {e}")
    #         return False, local_version, ""
        
    # def get_download_url(self, mod_url):
    #     '''Extract the correct download URL from the GameBanana page'''
    #     response = requests.get(mod_url)
        
    #     if response.status_code != 200:
    #         raise Exception(f"Failed to fetch the mod page: {response.status_code}")
        
    #     soup = BeautifulSoup(response.text, 'html.parser')
        
    #     # Find the DownloadLink GreenColor
    #     download_link_tag = soup.find('a', class_='DownloadLink GreenColor')
        
    #     if download_link_tag:
    #         # Extract the number after '#FileInfo_'
    #         href = download_link_tag.get('href')
    #         download_id = href.split('#FileInfo_')[-1]  # Get the number after #FileInfo_
            
    #         # Create the correct download URL
    #         download_url = f'https://gamebanana.com/dl/{download_id}'
    #         return download_url
    #     else:
    #         raise Exception("Download link not found on the mod page")
        
    # def download_mod(self, mod_url, download_path=None):
    #     '''Function to download the mod from the GameBanana page'''
    #     try:
    #         # First, get the actual download URL
    #         actual_download_url = self.get_download_url(mod_url)
            
    #         print(f"Download URL: {actual_download_url}")
            
    #         # Download the mod from the URL
    #         response = requests.get(actual_download_url, stream=True)
            
    #         if response.status_code != 200:
    #             raise Exception(f"Failed to download the mod: {response.status_code}")
            
    #         # Set default download path if not provided
    #         if download_path is None:
    #             download_path = str(Path.home() / "Downloads")

    #         # Extract the filename from the URL
    #         filename = actual_download_url.split('/')[-1]  # Use the ID part of the URL as the filename
    #         file_path = os.path.join(download_path, filename)
            
    #         # Download the file and save it
    #         with open(file_path, 'wb') as f:
    #             for chunk in response.iter_content(chunk_size=1024):
    #                 if chunk:
    #                     f.write(chunk)
            
    #         print(f"Mod downloaded successfully: {file_path}")
    #         return file_path
    #     except Exception as e:
    #         print(f"Error: {e}")
    #         return None
