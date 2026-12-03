"""Where everything is: the inputs and intermediate files go in build/ (not in the repository)."""
import os, sys
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),'..'))
BUILD=os.path.join(ROOT,'build')
IA=os.path.join(BUILD,'ia')          # the Internet Archive's OCR files (ABBYY XML)
OCC=os.path.join(BUILD,'occ')        # every character cut out of every page, one file per page
AVG=os.path.join(BUILD,'avg')        # the averaged glyphs
TROFF=os.path.join(BUILD,'troff')    # troff's width tables
SCANS=os.path.join(ROOT,'scans')
sys.path.insert(0,os.path.join(ROOT,'..','common'))
for d in (BUILD,IA,OCC,AVG,TROFF): os.makedirs(d,exist_ok=True)
VOLUMES=['Programmers_Manual_Volume_2A','Programmers_Manual_Volume_2B','Volume_I']
