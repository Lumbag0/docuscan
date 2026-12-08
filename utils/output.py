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
    print("[+] " + Fore.RED + "ERROR:", end=" ")
    print(Style.RESET_ALL + error_message)
