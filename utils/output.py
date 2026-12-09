"""
    File that contains all the printing functions
"""
from colorama import Fore, Style

def banner():
    """
        Print the banner for the program
    """
    banner = r"""
         _____                    _____
        |  __ \                  / ____|
        | |  | | ___   ___ _   _| (___   ___ __ _ _ __
        | |  | |/ _ \ / __| | | |\___ \ / __/ _` | '_ \
        | |__| | (_) | (__| |_| |____) | (_| (_| | | | |
        |_____/ \___/ \___|\__,_|_____/ \___\__,_|_| |_|

        A Word Document analyzer
        Written by: Ethan Capehart, Nathan Galay
    """
    return banner

def print_error(error_message:str):
    """
        Print an error message with "ERRROR" in the color red
    """
    red_plus = Fore.RED + "+" + Style.RESET_ALL
    red_error = Fore.RED + "ERROR" + Style.RESET_ALL
    print(f"[{red_plus}] {red_error}: {error_message}")

def print_info(info_message:str):
    """
        Print an information message with "INFO" in the color blue
    """
    blue_plus = Fore.CYAN + "+" + Style.RESET_ALL
    blue_info = Fore.CYAN + "INFO" + Style.RESET_ALL
    print(f"[{blue_plus}] {blue_info}: {info_message}")

def print_item(item:str):
    """
        Prints an item with [-] (dash being green)
    """
    green_dash = Fore.GREEN + "-" + Style.RESET_ALL
    print(f"[{green_dash}] {item}")

def print_properties(properties:dict):
    """
        Print out the dictionary of found properties
    """
    print("------------------------------------------ PROPERTIES ------------------------------------------")
    for keys in properties.keys():
        print_item(f"{keys}: {properties[keys]}")
    print()

def print_external_urls(urls:list):
    """
        Print out the list of urls
    """
    print("---------------------------------------- URLS (DEFANGED) ---------------------------------------")
    if urls is None:
        print_info("No external urls detected!")
    else:
        for url in urls:
            print_item(url)
    print()