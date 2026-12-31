"""Build a face's fonts from its read prints: trace each character's print at the face's chosen size, space the
characters from the gaps between them in the page's lines set solid, and write the OTF and TTF.

    python3 tools/build.py [face ...]      # fonts/otf, fonts/ttf; build/glyphs-<Face>.pkl
"""
import unicodedata
import os, sys, json, pickle, numpy as np, cv2

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, '..', '..', 'common'))
import sources as S, read as R
import trace
from level import level
from fontio import draw, autohint
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.t2CharStringPen import T2CharStringPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.pens.reverseContourPen import ReverseContourPen
from fontTools.pens.boundsPen import BoundsPen
from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
from fontTools.agl import UV2AGL

ROOT = os.path.join(HERE, '..')
BUILD = R.BUILD
UPM = 1000
# Each font's version (raised whenever the font changes)
VERSIONS = {'BaskervilleOldFace': '1.000', 'ThorowgoodRoman': '1.000', 'ThorowgoodItalic': '1.000', 'ModernNo20': '1.000',
            'ModernNo20Italic': '1.000', 'Bodoni': '1.000',
            'BodoniItalic': '1.000', 'CaslonOldFace': '1.000',
            'CaslonOldFaceItalic': '1.000', 'ModernNo17': '1.000', 'ModernNo17Italic': '1.000',
            'OldStyleNo5': '1.000', 'OldStyleNo5Italic': '1.000', 'CheltenhamItalic': '1.000',
            'Cheltenham': '1.000',
    'OldStyleNo2': '1.000',
    'OldStyleNo2Italic': '1.000',
    'WestminsterOldStyle': '1.000',
    'Verona': '1.000',
    'CaslonOldFaceHeavy': '1.000',
    'ConsortBoldCondensed': '1.000',
    'ConsortBold': '1.000',
    'WindsorElongated': '1.000',
    'BoldLatin': '1.000',
    'KeyboardLight': '1.000',
    'Keyboard': '1.000',
    'ElongatedSansSerifs': '1.000',
    'GranbyLight': '1.000',
    'Planting': '1.000',
    'PlantingItalic': '1.000',
    'Time': '1.000',
    'TimeItalic': '1.000',
    'TimeBold': '1.000',
    'WinchesterMedium': '1.000',
    'WinchesterMediumItalic': '1.000',
    'CheltenhamBold': '1.000',
    'CheltenhamBoldItalic': '1.000',
    'Vibia': '1.000',
    'VeronaBoldCondensed': '1.000',
    'VibiaItalic': '1.000',
    'ClearBold': '1.000',
    'ClearBoldItalic': '1.000',
    'ClearExtraBold': '1.000',
    'VeronaExtraBold': '1.000',
    'VeronaItalic': '1.000',
    'VeronaBold': '1.000',
    'VeronaBoldItalic': '1.000',
    'VibiaTitling': '1.000',
    'GranbyLightItalic': '1.000',
    'GranbyLightCondensed': '1.000',
    'GranbyItalic': '1.000',
    'Granby': '1.000',
    'GranbyCondensed': '1.000',
    'GranbyBold': '1.000',
    'GranbyBoldCondensed': '1.000',
    'GranbyExtraBold': '1.000',
    'GranbyElephant': '1.000',
    'GranbyShadow': '1.000',
    'GranbyInlined': '1.000',
    'CondensedSansSerifsNo5': '1.000',
    'GrotesqueNo6': '1.000',
    'GrotesqueNo10': '1.000',
    'CondensedSansSerifsNo10': '1.000',
    'CondensedSansSerifsItalic': '1.000',
    'CondensedSansSerifsNo7': '1.000',
    'CondensedSansSerifsNo12': '1.000',
    'NarrowSansItalic': '1.000',
    'GrotesqueNo18': '1.000',
    'CondensedSansSerifsNo6': '1.000',
    'GrotesqueNo9': '1.000',
    'GrotesqueNo9Italic': '1.000',
    'GrotesqueNo8': '1.000',
    'WideSans': '1.000',
    'DoricNo1Italic': '1.000',
    'CondensedSansSerifsNo1': '1.000',
    'CondensedSansSerifsNo8': '1.000',
    'GrotesqueNo7': '1.000',
    'CondensedSansSerifsNo4': '1.000',
    'GrotesqueNo4': '1.000',
    'GrotesqueNo3': '1.000',
    'CondensedSansSerifsNo37': '1.000',
    'Echo': '1.000',
    'Chisel': '1.000',
    'ChiselExpanded': '1.000',
    'FrysOrnamented': '1.000',
    'SansSerifsShaded': '1.000',
    'OldFaceOpen': '1.000',
    'ThorneShaded': '1.000',
    'Dominus': '1.000',
    'Recherche': '1.000',
    'LondonScript': '1.000',
    'SaxonBlack': '1.000',
    'TudorBlack': '1.000',
    'FestivalText': '1.000',
    'AncientBlack': '1.000',
    'Bologna': '1.000',
    'Typewriter': '1.000',
    'TypewriterNo2': '1.000',
    'TypewriterNo3': '1.000',
    'UnionPearl': '1.000'}
NAMES = {'BaskervilleOldFace': 'Baskerville Old Face', 'ThorowgoodRoman': 'Thorowgood', 'ThorowgoodItalic': 'Thorowgood',
         'ModernNo20': 'Modern No. 20', 'ModernNo20Italic': 'Modern No. 20',
         'Bodoni': 'Bodoni', 'BodoniItalic': 'Bodoni', 'CaslonOldFace': 'Caslon Old Face',
         'CaslonOldFaceItalic': 'Caslon Old Face', 'ModernNo17': 'Modern No. 17',
         'ModernNo17Italic': 'Modern No. 17', 'OldStyleNo5': 'Old Style No. 5',
         'OldStyleNo5Italic': 'Old Style No. 5', 'Cheltenham': 'Cheltenham', 'CheltenhamItalic': 'Cheltenham',
    'OldStyleNo2': 'Old Style No. 2',
    'OldStyleNo2Italic': 'Old Style No. 2',
    'WestminsterOldStyle': 'Westminster Old Style',
    'Verona': 'Verona',
    'CaslonOldFaceHeavy': 'Caslon Old Face Heavy',
    'ConsortBoldCondensed': 'Consort Bold Condensed',
    'ConsortBold': 'Consort Bold',
    'WindsorElongated': 'Windsor Elongated',
    'BoldLatin': 'Bold Latin',
    'KeyboardLight': 'Keyboard Light',
    'Keyboard': 'Keyboard',
    'ElongatedSansSerifs': 'Elongated Sans Serifs',
    'GranbyLight': 'Granby Light',
    'Planting': 'Planting',
    'PlantingItalic': 'Planting',
    'Time': 'Time',
    'TimeItalic': 'Time',
    'TimeBold': 'Time',
    'WinchesterMedium': 'Winchester Medium',
    'WinchesterMediumItalic': 'Winchester Medium',
    'CheltenhamBold': 'Cheltenham',
    'CheltenhamBoldItalic': 'Cheltenham',
    'Vibia': 'Vibia',
    'VeronaBoldCondensed': 'Verona Bold Condensed',
    'VibiaItalic': 'Vibia',
    'ClearBold': 'Clear',
    'ClearBoldItalic': 'Clear',
    'ClearExtraBold': 'Clear Extra Bold',
    'VeronaExtraBold': 'Verona Extra Bold',
    'VeronaItalic': 'Verona',
    'VeronaBold': 'Verona',
    'VeronaBoldItalic': 'Verona',
    'VibiaTitling': 'Vibia Titling',
    'GranbyLightItalic': 'Granby Light',
    'GranbyLightCondensed': 'Granby Light Condensed',
    'GranbyItalic': 'Granby',
    'Granby': 'Granby',
    'GranbyCondensed': 'Granby Condensed',
    'GranbyBold': 'Granby',
    'GranbyBoldCondensed': 'Granby Condensed',
    'GranbyExtraBold': 'Granby Extra Bold',
    'GranbyElephant': 'Granby Elephant',
    'GranbyShadow': 'Granby Shadow',
    'GranbyInlined': 'Granby Inlined',
    'CondensedSansSerifsNo5': 'Condensed Sans Serifs No. 5',
    'GrotesqueNo6': 'Grotesque No. 6',
    'GrotesqueNo10': 'Grotesque No. 10',
    'CondensedSansSerifsNo10': 'Condensed Sans Serifs No. 10',
    'CondensedSansSerifsItalic': 'Condensed Sans Serifs',
    'CondensedSansSerifsNo7': 'Condensed Sans Serifs No. 7',
    'CondensedSansSerifsNo12': 'Condensed Sans Serifs No. 12',
    'NarrowSansItalic': 'Narrow Sans',
    'GrotesqueNo18': 'Grotesque No. 18',
    'CondensedSansSerifsNo6': 'Condensed Sans Serifs No. 6',
    'GrotesqueNo9': 'Grotesque No. 9',
    'GrotesqueNo9Italic': 'Grotesque No. 9',
    'GrotesqueNo8': 'Grotesque No. 8',
    'WideSans': 'Wide Sans',
    'DoricNo1Italic': 'Doric No. 1',
    'CondensedSansSerifsNo1': 'Condensed Sans Serifs No. 1',
    'CondensedSansSerifsNo8': 'Condensed Sans Serifs No. 8',
    'GrotesqueNo7': 'Grotesque No. 7',
    'CondensedSansSerifsNo4': 'Condensed Sans Serifs No. 4',
    'GrotesqueNo4': 'Grotesque No. 4',
    'GrotesqueNo3': 'Grotesque No. 3',
    'CondensedSansSerifsNo37': 'Condensed Sans Serifs No. 37',
    'Echo': 'Echo',
    'Chisel': 'Chisel',
    'ChiselExpanded': 'Chisel Expanded',
    'FrysOrnamented': "Fry's Ornamented",
    'SansSerifsShaded': 'Sans Serifs Shaded',
    'OldFaceOpen': 'Old Face Open',
    'ThorneShaded': 'Thorne Shaded',
    'Dominus': 'Dominus',
    'Recherche': 'Recherché',
    'LondonScript': 'London Script',
    'SaxonBlack': 'Saxon Black',
    'TudorBlack': 'Tudor Black',
    'FestivalText': 'Festival Text',
    'AncientBlack': 'Ancient Black',
    'Bologna': 'Bologna',
    'Typewriter': 'Typewriter',
    'TypewriterNo2': 'Typewriter No. 2',
    'TypewriterNo3': 'Typewriter No. 3',
    'UnionPearl': 'Union Pearl'}
STYLE = {'GranbyBoldCondensed': 'Bold', 'GranbyBold': 'Bold', 'VeronaBoldItalic': 'Bold Italic', 'VeronaBold': 'Bold', 'ClearBoldItalic': 'Bold Italic', 'ClearBold': 'Bold', 'CheltenhamBoldItalic': 'Bold Italic', 'CheltenhamBold': 'Bold', 'TimeBold': 'Bold', 'ThorowgoodItalic': 'Italic', 'ModernNo20Italic': 'Italic', 'BodoniItalic': 'Italic',
         'CaslonOldFaceItalic': 'Italic', 'ModernNo17Italic': 'Italic', 'OldStyleNo5Italic': 'Italic', 'CheltenhamItalic': 'Italic',
    'OldStyleNo2Italic': 'Italic',
    'PlantingItalic': 'Italic',
    'TimeItalic': 'Italic',
    'WinchesterMediumItalic': 'Italic',
    'VibiaItalic': 'Italic',
    'VeronaItalic': 'Italic',
    'GranbyLightItalic': 'Italic',
    'GranbyItalic': 'Italic',
    'CondensedSansSerifsItalic': 'Italic',
    'NarrowSansItalic': 'Italic',
    'GrotesqueNo9Italic': 'Italic',
    'DoricNo1Italic': 'Italic',
    'UnionPearl': 'Italic'}               # (Regular otherwise)
# The size each face is drawn from: the largest that shows every character.  The page's larger sizes are cut
# differently (Baskerville Old Face's capitals 750 units high on their body at 30-72 point, 679 at 24; its lower
# case wider for its height), so one size is used throughout.
# Thorowgood's sizes differ more: its capitals 690-796 units high at 12-60 point, its 30 point O 703 units wide and
# its 12 point 923; only 12 point shows every character.
SIZE = {'BaskervilleOldFace': 24, 'ThorowgoodRoman': 12, 'ThorowgoodItalic': 12, 'ModernNo20': 24, 'ModernNo20Italic': 18, 'Bodoni': 36, 'BodoniItalic': 24,
        'CaslonOldFace': 14, 'CaslonOldFaceItalic': 14, 'ModernNo17': 12, 'ModernNo17Italic': 12, 'OldStyleNo5': 30, 'OldStyleNo5Italic': 36, 'Cheltenham': 36, 'CheltenhamItalic': 36,
    'OldStyleNo2': 30,
    'OldStyleNo2Italic': 30,
    'WestminsterOldStyle': 24,
    'Verona': 36,
    'CaslonOldFaceHeavy': 48,
    'ConsortBoldCondensed': 30,
    'ConsortBold': 36,
    'WindsorElongated': 36,
    'BoldLatin': 24,
    'KeyboardLight': 72,
    'Keyboard': 72,
    'ElongatedSansSerifs': 48,
    'GranbyLight': 48,
    'Planting': 18,
    'PlantingItalic': 18,
    'Time': 48,
    'TimeItalic': 24,
    'TimeBold': 36,
    'WinchesterMedium': 24,
    'WinchesterMediumItalic': 24,
    'CheltenhamBold': 30,
    'CheltenhamBoldItalic': 30,
    'Vibia': 48,
    'VeronaBoldCondensed': 48,
    'VibiaItalic': 36,
    'ClearBold': 48,
    'ClearBoldItalic': 48,
    'ClearExtraBold': 48,
    'VeronaExtraBold': 48,
    'VeronaItalic': 36,
    'VeronaBold': 48,
    'VeronaBoldItalic': 24,
    'VibiaTitling': 48,
    'GranbyLightItalic': 48,
    'GranbyLightCondensed': 48,
    'GranbyItalic': 48,
    'Granby': 30,
    'GranbyCondensed': 48,
    'GranbyBold': 30,
    'GranbyBoldCondensed': 30,
    'GranbyExtraBold': 30,
    'GranbyElephant': 36,
    'GranbyShadow': 72,
    'GranbyInlined': 48,
    'CondensedSansSerifsNo5': 36,
    'GrotesqueNo6': 36,
    'GrotesqueNo10': 42,
    'CondensedSansSerifsNo10': 42,
    'CondensedSansSerifsItalic': 36,
    'CondensedSansSerifsNo7': 30,
    'CondensedSansSerifsNo12': 30,
    'NarrowSansItalic': 30,
    'GrotesqueNo18': 30,
    'CondensedSansSerifsNo6': 30,
    'GrotesqueNo9': 30,
    'GrotesqueNo9Italic': 30,
    'GrotesqueNo8': 30,
    'WideSans': 18,
    'DoricNo1Italic': 24,
    'CondensedSansSerifsNo1': 36,
    'CondensedSansSerifsNo8': 36,
    'GrotesqueNo7': 24,
    'CondensedSansSerifsNo4': 36,
    'GrotesqueNo4': 36,
    'GrotesqueNo3': 48,
    'CondensedSansSerifsNo37': 36,
    'Echo': 84,
    'Chisel': 48,
    'ChiselExpanded': 36,
    'FrysOrnamented': 60,
    'SansSerifsShaded': 36,
    'OldFaceOpen': 60,
    'ThorneShaded': 48,
    'Dominus': 48,
    'Recherche': 24,
    'LondonScript': 48,
    'SaxonBlack': 36,
    'TudorBlack': 48,
    'FestivalText': 36,
    'AncientBlack': 48,
    'Bologna': 36,
    'Typewriter': 10,
    'TypewriterNo2': 12,
    'TypewriterNo3': 12,
    'UnionPearl': 22}
# A face no one of whose sizes shows every character: the sizes it is drawn from, each character from the first
# that shows it, and the size whose body its units are measured on.  Modern No. 20's 14, 18 and 30 point agree in
# their proportions to within a few hundredths; its 24 point is the same design, 14 per cent smaller on its body
# (and its largest prints with a lower case); its 36 point is cut narrower, and with its 48 point is passed over.
# After 24 point, 30 point (twice the pixels of 14 point to the em); at 14 point a pixel's blur is a tenth of a stem.
SOURCES = {'ModernNo20': [24, 30, 18, 14], 'ModernNo20Italic': [18, 14, 10], 'Bodoni': [36, 30, 24, 18, 14, 12],
           'BodoniItalic': [24, 18, 12], 'OldStyleNo5': [30, 24, 18, 14],
           'OldStyleNo5Italic': [36, 30, 24, 18, 14, 12], 'Cheltenham': [36, 30, 24, 18, 14, 12],
           'CheltenhamItalic': [36, 30, 24, 18, 14, 12],
    'OldStyleNo2': [30, 24, 18, 14, 12],
    'OldStyleNo2Italic': [30, 24, 18, 14, 12],
    'WestminsterOldStyle': [24, 18, 14, 12],
    'Verona': [36, 30, 24, 18, 14, 12],
    'CaslonOldFaceHeavy': [48, 36, 30, 24, 18, 14],
    'ConsortBoldCondensed': [30, 24, 18, 14, 12],
    'ConsortBold': [36, 30, 24, 18, 14],
    'WindsorElongated': [36, 30, 24, 18, 14],
    'BoldLatin': [24, 18, 12],
    'KeyboardLight': [72, 60, 48, 36, 30, 24, 18],
    'Keyboard': [72, 60, 48, 36, 30, 24, 18],
    'ElongatedSansSerifs': [48, 36, 30, 24, 22, 20, 18],
    'GranbyLight': [48, 42, 36, 30, 18, 14, 12, 10],
    'Planting': [18, 14, 12],
    'PlantingItalic': [18, 14, 12],
    'Time': [48, 36, 30, 24, 18],
    'TimeItalic': [24, 18, 14],
    'TimeBold': [36, 30, 24, 18, 14],
    'WinchesterMedium': [24, 18, 14, 12],
    'WinchesterMediumItalic': [24, 18, 14],
    'CheltenhamBold': [30, 24, 18, 14, 12],
    'CheltenhamBoldItalic': [30, 24, 18, 14, 12],
    'Vibia': [48, 42, 36, 30, 24, 18, 14],
    'VeronaBoldCondensed': [48, 42, 36, 30, 24, 18, 14, 12],
    'VibiaItalic': [36, 30, 24, 18, 14],
    'ClearBold': [48, 42, 36, 30, 24, 18, 14],
    'ClearBoldItalic': [48, 42, 36, 30, 24, 18, 14],
    'ClearExtraBold': [48, 42, 36, 30, 24, 18, 14],
    'VeronaExtraBold': [48, 42, 36, 30, 24, 18, 14, 12],
    'VeronaItalic': [36, 30, 24, 18, 14, 12],
    'VeronaBold': [48, 42, 36, 30, 24, 18, 14, 12],
    'VeronaBoldItalic': [24, 18, 14, 12],
    'VibiaTitling': [48, 42, 36, 30, 24, 18],
    'GranbyLightItalic': [48, 42, 36, 30, 18, 14, 12, 10, 8],
    'GranbyLightCondensed': [48, 36, 30, 24, 18, 14, 12],
    'GranbyItalic': [48, 42, 36, 30, 18, 14, 12, 10, 8],
    'Granby': [30, 24, 18, 14, 12],
    'GranbyCondensed': [48, 42, 36, 30, 24, 18, 14, 12, 10],
    'GranbyBold': [30, 24, 18, 14, 12],
    'GranbyBoldCondensed': [30, 24, 18, 14, 12],
    'GranbyExtraBold': [30, 24, 18, 14, 12, 10],
    'GranbyElephant': [36, 30, 24, 18, 14, 12],
    'GranbyShadow': [72, 60, 48, 36, 30, 24],
    'GranbyInlined': [48, 36, 30, 24, 18],
    'CondensedSansSerifsNo5': [36, 24, 18, 12, 10],
    'GrotesqueNo6': [36, 30, 24, 18, 12, 10],
    'GrotesqueNo10': [42, 30, 24, 18, 14, 12, 10],
    'CondensedSansSerifsNo10': [42, 30, 24, 18, 14, 12],
    'CondensedSansSerifsItalic': [36, 24, 18, 12, 10],
    'CondensedSansSerifsNo7': [30, 24, 18, 14, 12],
    'CondensedSansSerifsNo12': [30, 24, 18, 14],
    'NarrowSansItalic': [30, 24, 18, 14, 12],
    'GrotesqueNo18': [30, 24, 18, 14, 12, 10],
    'CondensedSansSerifsNo6': [30, 24, 18, 14, 12],
    'GrotesqueNo9': [30, 24, 18, 14, 12, 10],
    'GrotesqueNo9Italic': [30, 24, 18, 14, 12, 10],
    'GrotesqueNo8': [30, 24, 18, 14, 12, 10],
    'WideSans': [18, 14, 12, 10],
    'DoricNo1Italic': [24, 18, 12],
    'CondensedSansSerifsNo1': [36, 30, 24, 18],
    'CondensedSansSerifsNo8': [36, 30, 24, 21, 18, 16],
    'GrotesqueNo7': [24, 20, 18, 15, 12, 11, 10],
    'CondensedSansSerifsNo4': [36, 30, 24, 18],
    'GrotesqueNo4': [36, 30, 24, 18, 14, 12],
    'GrotesqueNo3': [48, 36, 30, 24, 18, 14, 12],
    'CondensedSansSerifsNo37': [36, 30, 24, 18],
    'Echo': [84, 72, 60, 48],
    'Chisel': [48, 36, 30, 60],
    'ChiselExpanded': [36, 30, 18, 42],
    'FrysOrnamented': [60, 48, 35, 24],
    'SansSerifsShaded': [36, 30, 14],
    'OldFaceOpen': [60, 48, 39, 30, 24, 18, 14, 12],
    'ThorneShaded': [48, 36, 27, 24],
    'Dominus': [48, 36, 30, 24, 18, 14, 12],
    'Recherche': [24, 18, 12, 10],
    'LondonScript': [48, 36, 30, 24, 18],
    'SaxonBlack': [36, 27, 22, 18, 12, 90, 60, 48],
    'TudorBlack': [48, 36, 30, 24, 18, 15, 12],
    'FestivalText': [36, 30, 24, 18, 14, 12],
    'AncientBlack': [48, 36, 27, 24, 18, 14, 13, 12, 10],
    'Bologna': [36, 24, 18, 14, 46],
    'Typewriter': [10],
    'TypewriterNo2': [12],
    'TypewriterNo3': [12],
    'UnionPearl': [22]}
# a character taken from a given size, whatever comes first: Modern No. 20 Italic's 14 point $ has a stub of a
# stroke above and below its S, its 10 point one a stroke the full height, as the roman's
# (Consort Bold Condensed's 30 point f overhangs the g after it, unlike its smaller sizes' f, whose spacing is fitted)
# Characters whose print at the size drawn from has lost a hairline in tracing, from another size, which may be one
# not otherwise drawn from: Baskerville Old Face's D (the joint of its top) and y (its arms' joint), Modern No. 20
# Italic's T, Old Style No. 2 Italic's E and G, Thorowgood Italic's x (its lower right hairline)
PREFER = {
    'SaxonBlack': {c: 18 for c in '1234567890'},  # (its 48 point 2 3 4 cut larger than its other sizes' figures)
    'GranbyShadow': {c: 30 for c in 'HIJ'},  # (its 60 point H's right stem, apart, read as its I)
          'OldFaceOpen': {c: 24 for c in 'HI'},  # (its 48 point H's stems apart, read as H and I)
          # (its 42 and 30 point lower case cut with a taller x-height than its 24 point's: all of it from 18 point)
          # (and its Z from 10 point, its 12 point Z printing short)
          'GrotesqueNo10': {**{c: 18 for c in 'abcdefghijklmnopqrstuvwxyzœ'}, 'Z': 10},
          # (its 30 point lower case, a to o, and 24 point, p to z, sharing no letters to scale them by: all of it from 14
          # point)
          'GrotesqueNo8': {c: 14 for c in 'abcdefghijklmnopqrstuvwxyz'},
          'Vibia': {c: 14 for c in '123'}, 'TimeBold': {'f': 24}, 'ConsortBoldCondensed': {'f': 18},
          'ModernNo20Italic': {'$': 10, 'T': 14, 'r': 14, 'n': 14, 'u': 14},
          # (Modern No. 20's 24 point a, r and D, and its italic's 18 point u, broken at a joint or notched)
          'ModernNo20': {'a': 48, 'r': 36, 'D': 48},
          'WinchesterMediumItalic': {'m': 14}, 'WinchesterMedium': {'n': 18}, 'BaskervilleOldFace': {'D': 60, 'y': 30},
          'OldStyleNo2Italic': {'E': 18, 'G': 14}, 'ThorowgoodItalic': {'x': 30, 'w': 30},
          'GranbyBoldCondensed': {'Q': 18},   # (its 24 point Q's top flat, cornered at the left)
          'ThorowgoodRoman': {'c': 18, 'g': 18, 'w': 30, '5': 18}}   # (its 12 point c's top hairline, g's loop, w's arm and
          # 5's ball broken)
# a character taken from a given line (counted from 0) instead: Modern No. 17 Italic's alphabet sets u against the
# v, which takes the end of its last stroke, and b against the a, which leaves a sliver on it; its text shows both clear
ALIGN_TOP = {'Cheltenham': {'j': 'i'}}
# characters left out: Grotesque No. 6's ff fl ffi ffl, shown only at 12 point and 10, too rough at the sizes drawn to
# (its f and i and l set them instead)
OMIT = {'GrotesqueNo6': 'ﬀﬂﬃﬄ'}
PREFER_LINE = {'ModernNo17Italic': {'u': 1, 'b': 7}}
# characters to be drawn from one size together: the first of SOURCES that shows them all (Modern No. 20's 30 point
# has only the figures 1 to 6)
TOGETHER = {'ModernNo20': ['1234567890'], 'ModernNo20Italic': ['1234567890'], 'Bodoni': ['1234567890'], 'BodoniItalic': ['1234567890'],
            'OldStyleNo5': ['1234567890'], 'OldStyleNo5Italic': ['1234567890'],
            'Cheltenham': ['1234567890'], 'CheltenhamItalic': ['1234567890'],
    'OldStyleNo2': ['1234567890'],
    'OldStyleNo2Italic': ['1234567890'],
    'WestminsterOldStyle': ['1234567890'],
    'Verona': ['1234567890'],
    'CaslonOldFaceHeavy': ['1234567890'],
    'ConsortBoldCondensed': ['1234567890'],
    'ConsortBold': ['1234567890'],
    'WindsorElongated': ['1234567890'],
    'BoldLatin': ['1234567890'],
    'KeyboardLight': ['1234567890'],
    'Keyboard': ['1234567890'],
    'ElongatedSansSerifs': ['1234567890'],
    'GranbyLight': ['1234567890'],
    'Planting': ['1234567890'],
    'PlantingItalic': ['1234567890'],
    'Time': ['1234567890'],
    'TimeItalic': ['1234567890'],
    'TimeBold': ['1234567890'],
    'WinchesterMedium': ['1234567890'],
    'WinchesterMediumItalic': ['1234567890'],
    'CheltenhamBold': ['1234567890'],
    'CheltenhamBoldItalic': ['1234567890'],
    'Vibia': ['1234567890'],
    'VeronaBoldCondensed': ['1234567890'],
    'VibiaItalic': ['1234567890'],
    'ClearBold': ['1234567890'],
    'ClearBoldItalic': ['1234567890'],
    'ClearExtraBold': ['1234567890'],
    'VeronaExtraBold': ['1234567890'],
    'VeronaItalic': ['1234567890'],
    'VeronaBold': ['1234567890'],
    'VeronaBoldItalic': ['1234567890'],
    'VibiaTitling': ['1234567890'],
    'GranbyLightItalic': ['1234567890'],
    'GranbyLightCondensed': ['1234567890'],
    'GranbyItalic': ['1234567890'],
    'Granby': ['1234567890'],
    'GranbyCondensed': ['1234567890'],
    'GranbyBold': ['1234567890'],
    'GranbyBoldCondensed': ['1234567890'],
    'GranbyExtraBold': ['1234567890'],
    'GranbyElephant': ['1234567890'],
    'GranbyShadow': ['1234567890'],
    'GranbyInlined': ['1234567890'],
    'CondensedSansSerifsNo5': ['1234567890'],
    'GrotesqueNo6': ['1234567890'],
    'GrotesqueNo10': ['1234567890'],
    'CondensedSansSerifsNo10': ['1234567890'],
    'CondensedSansSerifsItalic': ['1234567890'],
    'CondensedSansSerifsNo7': ['1234567890'],
    'CondensedSansSerifsNo12': ['1234567890'],
    'NarrowSansItalic': ['1234567890'],
    'GrotesqueNo18': ['1234567890'],
    'CondensedSansSerifsNo6': ['1234567890'],
    'GrotesqueNo9': ['1234567890'],
    'GrotesqueNo9Italic': ['1234567890'],
    'GrotesqueNo8': ['1234567890'],
    'WideSans': ['1234567890'],
    'DoricNo1Italic': ['1234567890'],
    'CondensedSansSerifsNo1': ['1234567890'],
    'CondensedSansSerifsNo8': ['1234567890'],
    'GrotesqueNo7': ['1234567890'],
    'CondensedSansSerifsNo4': ['1234567890'],
    'GrotesqueNo4': ['1234567890'],
    'GrotesqueNo3': ['1234567890'],
    'CondensedSansSerifsNo37': ['1234567890'],
    'Echo': ['1234567890'],
    'Chisel': ['1234567890'],
    'ChiselExpanded': ['1234567890'],
    'SansSerifsShaded': ['1234567890'],
    'OldFaceOpen': ['1234567890'],
    'ThorneShaded': ['1234567890'],
    'Dominus': ['1234567890'],
    'Recherche': ['1234567890'],
    'LondonScript': ['1234567890'],
    'SaxonBlack': ['1234567890'],
    'TudorBlack': ['1234567890'],
    'FestivalText': ['1234567890'],
    'AncientBlack': ['1234567890'],
    'Bologna': ['1234567890'],
    'Typewriter': ['1234567890'],
    'TypewriterNo2': ['1234567890'],
    'TypewriterNo3': ['1234567890']}
BODY = {'ModernNo20': 18, 'ModernNo20Italic': 14, 'Bodoni': 30, 'BodoniItalic': 18, 'OldStyleNo5': 18, 'OldStyleNo5Italic': 18, 'Cheltenham': 18, 'CheltenhamItalic': 18,
    'OldStyleNo2': 18,
    'OldStyleNo2Italic': 18,
    'WestminsterOldStyle': 18,
    'Verona': 18,
    'CaslonOldFaceHeavy': 18,
    'ConsortBoldCondensed': 18,
    'ConsortBold': 18,
    'WindsorElongated': 18,
    'BoldLatin': 18,
    'KeyboardLight': 24,
    'Keyboard': 24,
    'ElongatedSansSerifs': 18,
    'GranbyLight': 18,
    'Planting': 12,
    'PlantingItalic': 12,
    'Time': 18,
    'TimeItalic': 18,
    'TimeBold': 18,
    'WinchesterMedium': 14,
    'WinchesterMediumItalic': 14,
    'CheltenhamBold': 14,
    'CheltenhamBoldItalic': 14,
    'Vibia': 14,
    'VeronaBoldCondensed': 18,
    'VibiaItalic': 14,
    'ClearBold': 18,
    'ClearBoldItalic': 18,
    'ClearExtraBold': 18,
    'VeronaExtraBold': 18,
    'VeronaItalic': 18,
    'VeronaBold': 18,
    'VeronaBoldItalic': 18,
    'VibiaTitling': 18,
    'GranbyLightItalic': 18,
    'GranbyLightCondensed': 18,
    'GranbyItalic': 18,
    'Granby': 18,
    'GranbyCondensed': 18,
    'GranbyBold': 18,
    'GranbyBoldCondensed': 18,
    'GranbyExtraBold': 18,
    'GranbyElephant': 18,
    'GranbyShadow': 18,
    'GranbyInlined': 18,
    'CondensedSansSerifsNo5': 18,
    'GrotesqueNo6': 18,
    'GrotesqueNo10': 18,
    'CondensedSansSerifsNo10': 18,
    'CondensedSansSerifsItalic': 18,
    'CondensedSansSerifsNo7': 18,
    'CondensedSansSerifsNo12': 18,
    'NarrowSansItalic': 18,
    'GrotesqueNo18': 18,
    'CondensedSansSerifsNo6': 18,
    'GrotesqueNo9': 18,
    'GrotesqueNo9Italic': 18,
    'GrotesqueNo8': 18,
    'WideSans': 18,
    'DoricNo1Italic': 18,
    'CondensedSansSerifsNo1': 18,
    'CondensedSansSerifsNo8': 18,
    'GrotesqueNo7': 18,
    'CondensedSansSerifsNo4': 18,
    'GrotesqueNo4': 18,
    'GrotesqueNo3': 18,
    'CondensedSansSerifsNo37': 18,
    'Echo': 18,
    'Chisel': 18,
    'ChiselExpanded': 18,
    'FrysOrnamented': 18,
    'SansSerifsShaded': 18,
    'OldFaceOpen': 18,
    'ThorneShaded': 18,
    'Dominus': 18,
    'Recherche': 18,
    'LondonScript': 18,
    'SaxonBlack': 18,
    'TudorBlack': 18,
    'FestivalText': 18,
    'AncientBlack': 18,
    'Bologna': 18,
    'Typewriter': 18,
    'TypewriterNo2': 18,
    'TypewriterNo3': 18,
    'UnionPearl': 18}
# the smoothing of the traced ink, in font units: about a pixel of the scan at the size drawn from
SIGMA = {'BaskervilleOldFace': 2.5, 'ThorowgoodRoman': 5.0, 'ThorowgoodItalic': 5.0, 'ModernNo20': 3.0, 'ModernNo20Italic': 4.0, 'Bodoni': 2.5, 'BodoniItalic': 2.5, 'CaslonOldFace': 4.0, 'CaslonOldFaceItalic': 5.0, 'ModernNo17': 3.0, 'ModernNo17Italic': 4.0, 'OldStyleNo5': 2.5, 'OldStyleNo5Italic': 2.5, 'Cheltenham': 2.5, 'CheltenhamItalic': 2.5,
    'OldStyleNo2': 2.5,
    'OldStyleNo2Italic': 2.5,
    'WestminsterOldStyle': 2.5,
    'Verona': 2.5,
    'CaslonOldFaceHeavy': 2.5,
    'ConsortBoldCondensed': 2.5,
    'ConsortBold': 2.5,
    'WindsorElongated': 2.5,
    'BoldLatin': 2.5,
    'KeyboardLight': 2.5,
    'Keyboard': 2.5,
    'ElongatedSansSerifs': 2.5,
    'GranbyLight': 2.5,
    'Planting': 2.5,
    'PlantingItalic': 2.5,
    'Time': 2.5,
    'TimeItalic': 2.5,
    'TimeBold': 2.5,
    'WinchesterMedium': 2.5,
    'WinchesterMediumItalic': 2.5,
    'CheltenhamBold': 2.5,
    'CheltenhamBoldItalic': 2.5,
    'Vibia': 2.5,
    'VeronaBoldCondensed': 2.5,
    'VibiaItalic': 2.5,
    'ClearBold': 2.5,
    'ClearBoldItalic': 2.5,
    'ClearExtraBold': 2.5,
    'VeronaExtraBold': 2.5,
    'VeronaItalic': 2.5,
    'VeronaBold': 2.5,
    'VeronaBoldItalic': 2.5,
    'VibiaTitling': 2.5,
    'GranbyLightItalic': 2.5,
    'GranbyLightCondensed': 2.5,
    'GranbyItalic': 2.5,
    'Granby': 2.5,
    'GranbyCondensed': 2.5,
    'GranbyBold': 2.5,
    'GranbyBoldCondensed': 2.5,
    'GranbyExtraBold': 2.5,
    'GranbyElephant': 2.5,
    'GranbyShadow': 2.5,
    'GranbyInlined': 2.5,
    'CondensedSansSerifsNo5': 2.5,
    'GrotesqueNo6': 2.5,
    'GrotesqueNo10': 2.5,
    'CondensedSansSerifsNo10': 2.5,
    'CondensedSansSerifsItalic': 2.5,
    'CondensedSansSerifsNo7': 2.5,
    'CondensedSansSerifsNo12': 2.5,
    'NarrowSansItalic': 2.5,
    'GrotesqueNo18': 2.5,
    'CondensedSansSerifsNo6': 2.5,
    'GrotesqueNo9': 2.5,
    'GrotesqueNo9Italic': 2.5,
    'GrotesqueNo8': 2.5,
    'WideSans': 2.5,
    'DoricNo1Italic': 2.5,
    'CondensedSansSerifsNo1': 2.5,
    'CondensedSansSerifsNo8': 2.5,
    'GrotesqueNo7': 2.5,
    'CondensedSansSerifsNo4': 2.5,
    'GrotesqueNo4': 2.5,
    'GrotesqueNo3': 2.5,
    'CondensedSansSerifsNo37': 2.5,
    'Echo': 2.5,
    'Chisel': 2.5,
    'ChiselExpanded': 2.5,
    'FrysOrnamented': 2.5,
    'SansSerifsShaded': 1.5,   # (its hairline outlines lost at 2.5)
    'OldFaceOpen': 2.5,
    'ThorneShaded': 2.5,
    'Dominus': 2.5,
    'Recherche': 2.5,
    'LondonScript': 2.5,
    'SaxonBlack': 2.5,
    'TudorBlack': 2.5,
    'FestivalText': 2.5,
    'AncientBlack': 2.5,
    'Bologna': 2.5,
    'Typewriter': 2.5,
    'TypewriterNo2': 2.5,
    'TypewriterNo3': 2.5,
    'UnionPearl': 2.5}
# the prints' ink raised to this power before tracing: Thorowgood Italic's and Modern No. 20's hairlines (serifs,
# the hooks of terminals) print grey, about 0.3 of solid ink, and would trace broken; on a solid stroke's soft edge
# this moves the traced edge out by under half a pixel
# single characters whose one print has a hairline too faint to trace whole, raised further (Caslon Old Face's B
# and its italic's o and z, Modern No. 17's Z: the page shows them only once)
# (and Baskerville Old Face's y, Modern No. 20 Italic's ffi and 14 point u, Saxon Black's m (its arches' hairlines), Ancient Black's 10 point figures
# and Sans Serifs Shaded's E and I, whose hairlines broke at the face's own)
CHAR_GAMMA = {'ModernNo17Italic': {c: 0.6 for c in 'dhr'}, 'VibiaItalic': {c: 0.6 for c in 'Hkl'}, 'CaslonOldFace': {'B': 0.6}, 'CaslonOldFaceItalic': {'o': 0.4, 'z': 0.6}, 'ModernNo17': {'Z': 0.45},
              'BaskervilleOldFace': {'y': 0.4}, 'ModernNo20Italic': {'ﬃ': 0.6, 'u': 0.65}, 'SaxonBlack': {'m': 0.5},
              'AncientBlack': {c: 0.5 for c in '1234567890'},
              'SansSerifsShaded': {'E': 0.25, 'I': 0.25}}
# characters printed heavier than the rest, their strokes thinned by so many units more: Granby Light Italic's ?, shown
# only at 8 point (and thinned, as a point, by half its size's amount), and Typewriter No. 3's m, n, p and z
# characters whose one print breaks a horizontal hairline, its ink closed across a gap under so many pixels wide:
# Modern No. 17's Z, its top bar broken on the page
CHAR_CLOSE = {'ModernNo17': {'Z': 9}}
CHAR_THIN = {'GranbyLightItalic': {'?': 14}, 'TypewriterNo3': {c: 12 for c in 'mnpz'}}
GAMMA = {'SansSerifsShaded': 0.4, 'ThorowgoodItalic': 0.5, 'ModernNo20': 0.7, 'ModernNo20Italic': 0.85}
# faces whose prints' grown edges stop short of a neighbour's ink: Thorowgood Italic's serif tips and balls come
# within 3 px of the next letter's
APART = {'ThorowgoodItalic', 'ModernNo20', 'ModernNo20Italic', 'BodoniItalic'}
NAME = {S.CT: 'c_t', '’': 'quoteright', '£': 'sterling', '&': 'ampersand', '$': 'dollar', 'æ': 'ae', 'œ': 'oe',
        'Æ': 'AE', 'Œ': 'OE', 'ﬀ': 'f_f', 'ﬁ': 'f_i', 'ﬂ': 'f_l', 'ﬃ': 'f_f_i', 'ﬄ': 'f_f_l'}
LIGATURE = {'ﬀ': 'ff', 'ﬁ': 'fi', 'ﬂ': 'fl', 'ﬃ': 'ffi', 'ﬄ': 'ffl', S.CT: 'ct'}
# Caslon Old Face's: Q with its tail under U or u, and the long s's ligatures; its uniform figures, as .lf
NAME.update({S.QU: 'Q_U', S.Qu: 'Q_u', 'ſ': 'longs'})
NAME.update({v: 'longs_' + '_'.join(k[1:]).replace('ſ', 'longs') for k, v in S.LONG.items()})
NAME.update({v: ('zero one two three four five six seven eight nine'.split())[int(d)] + '.lf'
             for d, v in S.LINING.items()})
LIGATURE.update({S.QU: 'QU', S.Qu: 'Qu', 'ﬆ': 'st'})
NAME['ﬆ'] = 's_t'
LIGATURE.update({v: k for k, v in S.LONG.items()})
LINED = ''.join(S.LINING.values())

# Side classes for spacing: sides alike in shape get alike side bearings, unless the gaps say otherwise
LEFT = {'stem': 'BDEFHIKLMNPRbhiklmnpruÆ', 'round': 'CGOQacdegoqœæŒ' + S.CT + S.QU + S.Qu, 'diag': 'AVWXYvwxy',
        'f': 'fﬀﬁﬂﬃﬄſ' + ''.join(S.LONG.values()), 'fig': '1234567890' + LINED}
RIGHT = {'stem': 'HIMNUadhilmnqu' + 'ﬁﬂﬃﬄ' + S.QU + S.Qu + ''.join(S.LONG[k] for k in ('ſh', 'ſi', 'ſl', 'ſſi', 'ſſl')),
         'round': 'BDOQPbop' + S.LONG['ſb'], 'diag': 'AKRVWXYkvwxy' + S.LONG['ſk'],
         'open': 'CEFLTZceæœÆŒrst' + S.LONG['ſt'] + 'ﬆ', 'fig': '1234567890' + LINED}
FREE_SWASH = {'CaslonOldFaceItalic'}
# marks whose two sides are alike, where the page sets each once in a row of punctuation that can't tell one's right
# side from the next one's left (Old Style No. 5 Italic's)
# lines whose sorts are letterspaced on the page, each fitted with a tracking of its own (Old Style No. 2 Italic's
# 14 and 12 point capitals)
# and words (line, word): Windsor Elongated's rows of punctuation, letterspaced
OWN_TRACKING = {'CheltenhamBoldItalic': (0, 2), 'OldStyleNo2Italic': (6, 7, 9), 'WindsorElongated': ((6, 1), (9, 2)), 'BoldLatin': ((5, 1), (7, 2)), 'KeyboardLight': ((5, 1), (7, 1)), 'Keyboard': ((5, 1), (7, 1)), 'ElongatedSansSerifs': ((6, 1), (7, 0))}
SYMMETRIC_MORE = {'OldStyleNo5Italic': '.:-!', 'Cheltenham': '.:-!', 'CheltenhamItalic': '.:-!',
    'OldStyleNo2': '.:-!',
    'OldStyleNo2Italic': '.:-!',
    'WestminsterOldStyle': '.:-!',
    'Verona': '.:-!',
    'CaslonOldFaceHeavy': '.:-!',
    'ConsortBoldCondensed': '.:-!',
    'ConsortBold': '.:-!',
    'WindsorElongated': '.:-!',
    'BoldLatin': '.:-!',
    'KeyboardLight': '.:-!',
    'Keyboard': '.:-!',
    'ElongatedSansSerifs': '.:-!',
    'GranbyLight': '.:-!',
    'Planting': '.:-!',
    'PlantingItalic': '.:-!',
    'Time': '.:-!',
    'TimeItalic': '.:-!',
    'TimeBold': '.:-!',
    'WinchesterMedium': '.:-!',
    'WinchesterMediumItalic': '.:-!',
    'CheltenhamBold': '.:-!',
    'CheltenhamBoldItalic': '.:-!',
    'Vibia': '.:-!',
    'VeronaBoldCondensed': '.:-!',
    'VibiaItalic': '.:-!',
    'ClearBold': '.:-!',
    'ClearBoldItalic': '.:-!',
    'ClearExtraBold': '.:-!',
    'VeronaExtraBold': '.:-!',
    'VeronaItalic': '.:-!',
    'VeronaBold': '.:-!',
    'VeronaBoldItalic': '.:-!',
    'VibiaTitling': '.:-!',
    'GranbyLightItalic': ':-!',
    'GranbyLightCondensed': '.:-!',
    'GranbyItalic': '.:-!',
    'Granby': ',.:-!',
    'GranbyCondensed': '.:-!',
    'GranbyBold': ',.:-!',
    'GranbyBoldCondensed': ',.:-!',
    'GranbyExtraBold': ',.:-!',
    'GranbyElephant': ',.:-!',
    'GranbyShadow': ',.:-!',
    'GranbyInlined': ',.:-!',
    'CondensedSansSerifsNo5': ',.:-!',
    'GrotesqueNo6': ',.:-!',
    'GrotesqueNo10': ',.:-!',
    'CondensedSansSerifsNo10': ',.:-!',
    'CondensedSansSerifsItalic': ',.:-!',
    'CondensedSansSerifsNo7': ',.:-!',
    'CondensedSansSerifsNo12': ',.:-!',
    'NarrowSansItalic': ',.:-!',
    'GrotesqueNo18': ',.:-!',
    'CondensedSansSerifsNo6': ',.:-!',
    'GrotesqueNo9': ',.:-!',
    'GrotesqueNo9Italic': ',.:-!',
    'GrotesqueNo8': ',.:-!',
    'WideSans': ',.:-!',
    'DoricNo1Italic': ',.:-!1234567890',
    'CondensedSansSerifsNo1': ',.:-!',
    'CondensedSansSerifsNo8': ',.:-!',
    'GrotesqueNo7': ',.:-!',
    'CondensedSansSerifsNo4': ',.:-!',
    'GrotesqueNo4': ',.:-!',
    'GrotesqueNo3': ',.:-!',
    'CondensedSansSerifsNo37': ',.:-!',
    'Echo': ',.:-!',
    'Chisel': ',.:-!',
    'ChiselExpanded': ',.:-!',
    'FrysOrnamented': ',.:-!',
    'SansSerifsShaded': ',.:-!',
    'OldFaceOpen': ',.:-!',
    'ThorneShaded': ',.:-!',
    'Dominus': ',.:-!',
    'Recherche': ',.:-!',
    'LondonScript': ',.:-!1234567890',
    'SaxonBlack': ',.:-!',
    'TudorBlack': ',.:-!',
    'FestivalText': ',.:-!',
    'AncientBlack': ',.:-!',
    'Bologna': ',.:-!',
    'Typewriter': ',.:-!',
    'TypewriterNo2': ',.:-!',
    'TypewriterNo3': ',.:-!',
    'UnionPearl': ',.'}
# a sort spaced as another: Caslon Old Face Italic's apostrophe, its comma raised, set once on its page (before a
# parenthesis)
SAME_SIDES = {'CondensedSansSerifsNo10': {'’': ','},  # (its ’ shown once, at 14 point, too loose)
              'CaslonOldFaceItalic': {'’': ','},
              # Old Style No. 5 Italic's swashes, set apart by spaces: their plain letters' sides
              'OldStyleNo5Italic': {S.SW[c]: c for c in 'ADEMNPRST'}}
# a side's bearing moved by so many units, where a kerned sort's overhang hid its gap on the page: Clear Bold
# Italic's J and j, their tails under the letter before, and f, its hook over the letter after
# pairs kerned, by so many units: Clear Bold Italic's f before the round lower case, its crossbar standing some
# 100 units further from an o, e or g than other letters stand from them (its side can't come in further, its hook
# then striking the ascenders after it)
KERN = {'ClearBoldItalic': {('f', 'acdegoq'): -70}}
SIDE_ADJUST = {'ClearBoldItalic': {('L', 'J'): -80, ('L', 'j'): -60, ('R', 'f'): -50},
               'VeronaItalic': {('R', 'f'): -50},
               # Recherché's Q, read from its Qu sort without the u: its bowl spaced as the O, its tail under the
               # letter after, as under the u
               'Recherche': {('R', 'Q'): -385}}
# faces whose figures' ink is centred in their common width: Grotesque No. 10's, fitted against its points, sat to the
# left, a wide gap before its comma and full stop and a narrow one after
CENTRED_FIGURES = {'GrotesqueNo10'}
UNLEVELLED = {'Planting': '1234567890', 'PlantingItalic': '1234567890', 'OldStyleNo2Italic': '1234567890', 'CaslonOldFace': '1234567890', 'CaslonOldFaceItalic': '1234567890',
              'OldStyleNo5': '2',     # (its 14 point 2's spur dips below its flat foot)
              'FestivalText': 'v'}    # (its v's flag curling up above the x-height)
SQUARED = {'Planting': '12068', 'PlantingItalic': '12068', 'CaslonOldFace': '12068', 'CaslonOldFaceItalic': '12068'}
SYMMETRIC = set('AHIMNOTUVWXYovwx')
# faces of one width for every character: the typewriters'
MONO = {'Typewriter', 'TypewriterNo2', 'TypewriterNo3'}
# a face's lines on another page, read as a face of their own, for its spacing alone: Bodoni's 10 point running
# text, which sets e between h and m and o before f, as its alphabets don't
ALSO = {'Bodoni': ['BodoniText']}
# a face's lines on another page, read as a face of their own, and drawn from as its own: Chisel's L, shown only on
# page 152, at 60 point; Chisel Expanded's 42 point, to link its sizes on page 155, which share no characters
JOIN = {'Chisel': ['ChiselLarge'], 'ChiselExpanded': ['ChiselExpandedLarge'],
        'SaxonBlack': ['SaxonBlackLarge'],   # (Saxon Black's 72, 60 and 48 point, on page 176)
        'UnionPearl': ['UnionPearlLower']}   # (Union Pearl's lower case, read at a darker threshold, apart)


def psname_of(face):
    return 'SB' + unicodedata.normalize('NFKD', NAMES[face]).encode('ascii', 'ignore').decode().replace(' ', '').replace('.', '').replace("'", '') + '-' + STYLE.get(face, 'Regular').replace(' ', '')


def sizes_text(face):
    """the sizes a font is drawn from, in words: '24 point specimen', '24, 18, 14 and 30 point specimens'"""
    ss = [str(x) for x in SOURCES.get(face, [SIZE[face]])]
    if len(ss) == 1: return f'{ss[0]} point specimen'
    return f'{", ".join(ss[:-1])} and {ss[-1]} point specimens'


def full_name(face):
    return 'SB ' + NAMES[face] + (' ' + STYLE[face] if face in STYLE else '')


SWASH = {v: S.LONG.get(k, k) for k, v in S.SW.items()}     # (a ligature's swash: the ligature's)


def gname(ch):
    if ch in SWASH: return gname(SWASH[ch]) + '.swsh'
    return NAME.get(ch) or UV2AGL.get(ord(ch)) or f'uni{ord(ch):04X}'


def ink_of(o, paper, solid, face):
    """the print's ink (0 to 1), its own pieces only: the scan's grey inside its mask, grown by 3 px for the soft
    edges of its strokes (in a face of APART, not onto a neighbour's ink); raised to a face's GAMMA"""
    m = cv2.dilate(o['mask'].astype(np.uint8), np.ones((7, 7), np.uint8)).astype(bool)
    if face in APART:
        other = (o['gray'] < S.FACES[face].get('ink', 0.5)) & ~o['mask']
        m &= ~cv2.dilate(other.astype(np.uint8), np.ones((3, 3), np.uint8)).astype(bool)
    a = np.clip((paper - o['gray']) / (paper - solid), 0, 1) ** CHAR_GAMMA.get(face, {}).get(o['ch'], GAMMA.get(face, 1.0)) * m
    if o['ch'] in CHAR_CLOSE.get(face, {}):
        w = CHAR_CLOSE[face][o['ch']]
        a = cv2.morphologyEx(a.astype(np.float32), cv2.MORPH_CLOSE, np.ones((1, w), np.uint8)).astype(a.dtype)
    return a


def raster(o, paper, solid, face, sc=(1.0, 1.0), thin=0.0):
    """the print's ink at a font unit to the pixel, padded, its size's scale (sx, sy) applied, and its strokes made
    thin units thinner; (ink, x of its left in units from the ink's left, y of its top in units above the baseline)"""
    k = UPM / R.em_px(o['size'])
    a = np.pad(ink_of(o, paper, solid, face), 4)
    big = cv2.resize(a, None, fx=k * sc[0], fy=k * sc[1], interpolation=cv2.INTER_CUBIC)
    if thin >= 1:
        w = int(round(thin)) + 1
        big = cv2.erode(big, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (w, w)))
    return np.clip(big, 0, 1), -4 * k * sc[0], (o['base'] - (o['y0'] - 4)) * k * sc[1]


# faces whose smaller sizes are cut (and print) with heavier strokes than their first: Granby Light's stems are
# about 50 units at 48 to 30 point, 63 at 18 and 75 at 14 to 10.  A character from such a size is thinned to the
# first size's stems (punctuation by half as much), and stays centred on its sort
# the size whose gaps the bearings are fitted to, where not the size drawn from: Clear Bold's 48 point is set
# tighter than every size below it (each of them tracked some 20 units looser), too tight for text
TRACK_FROM = {'ClearBold': 18, 'ClearBoldItalic': 18, 'VeronaBold': 24}
MATCH_STEMS = {'GrotesqueNo10', 'GranbyElephant', 'GranbyExtraBold', 'GranbyBoldCondensed', 'GranbyBold', 'GranbyCondensed', 'Granby', 'GranbyItalic', 'GranbyLightCondensed', 'GranbyLightItalic', 'VibiaTitling', 'VibiaItalic', 'Vibia', 'GranbyLight'}
STEMMED = 'bdhklmnprBDEFHIKLNPR'


def stems(occ, sc):
    """each size's median stem, in units: the left stem's ink across, 30 per cent up the letters of STEMMED"""
    out = {}
    for o in occ:
        if o['ch'] not in STEMMED or o['size'] not in sc: continue
        xs = np.flatnonzero(o['mask'][int(round(0.7 * (o['base'] - o['y0'])))])   # (row 0 the print's top)
        if not len(xs): continue
        run = 1
        while run < len(xs) and xs[run] == xs[0] + run: run += 1
        out.setdefault(o['size'], []).append(run * UPM / R.em_px(o['size']) * sc[o['size']][0])
    # (a size showing fewer than four such letters takes its stems from the sizes either side, by its size: Granby
    # Light Italic's 30 point shows only its R, heavier than its stems, and its u to z were thinned by 10 units for it)
    good = sorted((s_, float(np.median(v))) for s_, v in out.items() if len(v) >= 4)
    if not good: return {}
    return {s_: float(np.median(v)) if len(v) >= 4 else float(np.interp(s_, *zip(*good))) for s_, v in out.items()}


# a size's height scale set by hand where it shares too few characters with the others to fit: Vibia's 30 point
# line (S to Z, v to z, the figures 1 2 3), fitted some 5 per cent short, set so its capitals stand as tall as the
# 48 point's
SCALE_Y = {'Vibia': {30: 1.055}}


def scales(face, occ, srcs):
    """each size's scale (sx, sy) onto the face's units.  One size: none.  Several (Modern No. 20's 24 point is a
    smaller face on its body than its 14, 18 and 30): heights and widths are compared between sizes over the
    characters they share, and fitted (in logarithms) to the BODY size's; the first size, drawn from most, keeps
    its own proportions, scaled by its height, and the others are scaled to its proportions."""
    if len(srcs) == 1: return {srcs[0]: (1.0, 1.0)}
    body = BODY[face]; sizes = list(dict.fromkeys(srcs + [body]))
    ext = {}
    for o in occ:
        if o['size'] in sizes:
            k = UPM / R.em_px(o['size'])
            ext[(o['ch'], o['size'])] = ((o['x1'] - o['x0']) * k, (o['y1'] - o['y0']) * k)
    fit = []
    for axis in (0, 1):
        rows, rhs = [], []
        for i, a in enumerate(sizes):
            for b in sizes[i + 1:]:
                sh = [c for (c, s_) in ext if s_ == a and (c, b) in ext]
                if not sh: continue
                r = np.zeros(len(sizes)); r[sizes.index(b)] = 1; r[sizes.index(a)] = -1
                rows.append(r * len(sh) ** 0.5)
                rhs.append(np.median([np.log(ext[(c, a)][axis] / ext[(c, b)][axis]) for c in sh]) * len(sh) ** 0.5)
        r = np.zeros(len(sizes)); r[sizes.index(body)] = 100; rows.append(r); rhs.append(0)
        fit.append(np.exp(np.linalg.lstsq(np.array(rows), np.array(rhs), rcond=None)[0]))
    wx, hy = fit; P = sizes.index(srcs[0])
    out = {s_: (wx[i] * hy[P] / wx[P], hy[i]) for i, s_ in enumerate(sizes) if s_ in srcs}
    for s_, y in SCALE_Y.get(face, {}).items(): out[s_] = (out[s_][0], y)
    print('   scales:', ', '.join(f'{s_} pt x{v[0]:.3f} y{v[1]:.3f}' for s_, v in out.items()))
    return out


# faces whose prints carry specks of the page traced as contours of their own (Granby Elephant's 36 point d, a dot
# below its bowl): contours of less than 400 square units, a tenth of the least full stop's, passed over
DESPECK = {'GranbyElephant': 400, 'SansSerifsShaded': 3000, 'Typewriter': 2000}   # (each face's least area kept, in square units: Sans Serifs
# Shaded's broken hairline outline leaving bits; specks in the Typewriter's E and W)


def outline(o, paper, solid, face, sc=(1.0, 1.0), thin=0.0):
    ink, left, top = raster(o, paper, solid, face, sc, thin)
    segs = trace.trace(ink, SIGMA[face])
    if face in DESPECK:
        def area(c):
            ps = [q for sg in c for q in sg[1:]]
            return abs(sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(ps, ps[1:] + ps[:1]))) / 2
        segs = [c for c in segs if area(c) >= DESPECK[face]]
    return [[(s[0],) + tuple((q[0] + left, q[1] + top) for q in s[1:]) for s in c] for c in segs]


# capitals whose tops are serifs or flat strokes on the cap line
FLAT_CAPS = 'BDEFHIKLMNPRTUVWXYZÆŒ'


# characters fitted to a height (see build): the Typewriter's G and O, levelled up by their feet's overshoot to
# stand some 40 units over its capitals, its Z some 25 over and its X 30 under; Verona Bold's x and Vibia's x and
# z, levelled down by some 15 units to stand short of their v
FIT_HEIGHT = {'Typewriter': {'G': 672, 'O': 672, 'Z': 'E', 'X': 'E'}, 'VeronaBold': {'x': 'v'},
              'Vibia': {'x': 'v', 'z': 'v'}}


# a print turned on the page, turned back by so many degrees anticlockwise about its middle: Union Pearl's s,
# leaning some 10 degrees past its neighbours
ROTATE = {'UnionPearl': {'s': 8}}


def rotated(contours, deg):
    x0, y0, x1, y1 = bounds(contours); cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    c, s_ = np.cos(np.radians(deg)), np.sin(np.radians(deg))
    return [[(s[0],) + tuple((cx + (q[0] - cx) * c - (q[1] - cy) * s_, cy + (q[0] - cx) * s_ + (q[1] - cy) * c)
                            for q in s[1:]) for s in c_] for c_ in contours]


def stretched(contours, k):
    """the outline scaled upward by k from the baseline"""
    return [[(s[0],) + tuple((q[0], q[1] * k) for q in s[1:]) for s in c] for c in contours]


def bounds(contours):
    bp = BoundsPen(None); draw(bp, contours); return bp.bounds


def shift(contours, dx, dy=0.0):
    return [[(s[0],) + tuple((q[0] + dx, q[1] + dy) for q in s[1:]) for s in c] for c in contours]


def turned(contours, cx, cy):
    """turned half round about (cx, cy): a closing parenthesis from an opening one, as a compositor would"""
    return [[(s[0],) + tuple((2 * cx - q[0], 2 * cy - q[1]) for q in s[1:]) for s in c] for c in contours]


def spacing(occ, widths, sc, primary, free=(), symmetric='', own=()):
    """side bearings for every character, by least squares: each gap between two sorts set together is the first's
    right side bearing plus the second's left; sides of a class are drawn towards the class's own value, a
    symmetric letter's two sides towards each other, the figures to one width (cast on one set).  With prints of
    several sizes, each size but the primary one has a tracking of its own added to its gaps (a small size is
    fitted looser on its body than a large one), so that the bearings are the primary size's.  Lines in own (a page's
    letterspaced capitals) each have a tracking of their own; so do the words (line, word) in own."""
    chars = sorted(widths)
    ix = {}
    for c in chars: ix[('L', c)] = len(ix); ix[('R', c)] = len(ix)
    for side, cls in (('L', LEFT), ('R', RIGHT)):
        for name in cls: ix[(side, 'cls', name)] = len(ix)
    ix['fig'] = len(ix); ix['all'] = len(ix)
    sizes = sorted({o['size'] for o in occ}, reverse=True)
    if len(sizes) > 1:
        for s_ in sizes:
            if s_ != primary: ix[('track', s_)] = len(ix)
    for key in own: ix[('track', 'line', key)] = len(ix)
    rows, rhs, wts = [], [], []
    def eq(terms, v, w):
        r = np.zeros(len(ix))
        for key, c in terms: r[ix[key]] += c
        rows.append(r); rhs.append(v); wts.append(w)
    by = {}
    for o in occ: by.setdefault(o['line'], []).append(o)
    n = 0
    for li, L in by.items():
        L = sorted(L, key=lambda o: o['x0'])
        for a, b in zip(L, L[1:]):
            if a['word'] != b['word'] or a['ch'] not in widths or b['ch'] not in widths: continue
            k = UPM / R.em_px(a['size']) * sc[a['size']][0]
            track = [(('track', a['size']), 1)] if ('track', a['size']) in ix else []
            for key in (li, (li, a['word'])):
                if key in own: track = [(('track', 'line', key), 1)]
            eq([(('R', a['ch']), 1), (('L', b['ch']), 1)] + track, (b['x0'] - a['x1']) * k, 1.0); n += 1
    for side, cls in (('L', LEFT), ('R', RIGHT)):
        member = {c: name for name, cs in cls.items() for c in cs}
        for c in chars:
            if c in member: eq([((side, c), 1), ((side, 'cls', member[c]), -1)], 0, 0.5)
            else: eq([((side, c), 1), ('all', -1)], 0, 0.01 if c in free else 0.15)
    for c in chars:
        if c in SYMMETRIC or c in symmetric: eq([(('L', c), 1), (('R', c), -1)], 0, 0.7)
        if c in '1234567890' + LINED: eq([(('L', c), 1), (('R', c), 1), ('fig', -1)], -widths[c], 3.0)
    A = np.array(rows) * np.array(wts)[:, None]; b = np.array(rhs) * np.array(wts)
    x, *_ = np.linalg.lstsq(A, b, rcond=None)
    res = (np.array(rows) @ x - np.array(rhs))[:n]
    if len(sizes) > 1:
        # prints of different sizes disagree here and there (a kerned j's tail reaching under the i at 24 point
        # and not at 14): a gap more than 10 units off the fit counts for less (Huber's weights), twice over
        for _ in range(2):
            w = np.array(wts, float); w[:n] *= np.minimum(1.0, 10.0 / np.maximum(np.abs(res), 1e-9))
            x, *_ = np.linalg.lstsq(np.array(rows) * w[:, None], np.array(rhs) * w, rcond=None)
            res = (np.array(rows) @ x - np.array(rhs))[:n]
        print(f'   spacing: half the gaps fitted to within {np.median(np.abs(res)):.1f} units')
    print(f'   spacing: {n} gaps, residual {np.sqrt(np.mean(res ** 2)):.1f} units rms; figures {x[ix["fig"]]:.0f} wide'
          + ''.join(f'; {s_} pt tracked {x[ix[("track", s_)]]:+.0f}' for s_ in sizes if ('track', s_) in ix)
          + ''.join(f'; line {key} tracked {x[ix[("track", "line", key)]]:+.0f}' for key in own))
    return {c: (x[ix[('L', c)]], x[ix[('R', c)]]) for c in chars}


def build(face):
    data = pickle.load(open(os.path.join(BUILD, f'read-{face}.pkl'), 'rb'))
    for i, other in enumerate(JOIN.get(face, [])):
        data['occ'] += [dict(o, line=1000 * (i + 1) + o['line'])
                        for o in pickle.load(open(os.path.join(BUILD, f'read-{other}.pkl'), 'rb'))['occ']]
    size = SIZE[face]
    srcs = SOURCES.get(face, [size])
    # (Caslon Old Face Italic's old-fashioned ff, beside its long s's ligatures, is its ﬀ again: passed over)
    occ = [o for o in data['occ'] if o['size'] in srcs and o['ch'] != S.FF_OLD and o['ch'] not in OMIT.get(face, '')]
    # lines read from another page for the spacing alone, each its own line
    also = []
    for i, other in enumerate(ALSO.get(face, [])):
        for o in pickle.load(open(os.path.join(BUILD, f'read-{other}.pkl'), 'rb'))['occ']:
            if o['size'] not in srcs: also.append(dict(o, line=1000 * (i + 1) + o['line']))
    sc = scales(face, data['occ'] + also, srcs + sorted({o['size'] for o in also}, reverse=True))
    # the page's paper and its solid ink, for the prints' grey levels
    allg = np.concatenate([o['gray'][o['mask']] for o in occ])
    solid = float(np.percentile(allg, 5))
    paper = float(np.median(np.concatenate([o['gray'][~cv2.dilate(o['mask'].astype(np.uint8), np.ones((9, 9))).astype(bool)]
                                            for o in occ])))
    print(f'{face}: {len(occ)} prints at {", ".join(map(str, srcs))} point; paper {paper:.2f}, ink {solid:.2f}')
    # each character from the first of the sizes that shows it
    pick = {}
    for o in occ:
        if o['ch'] not in pick or srcs.index(o['size']) <= srcs.index(pick[o['ch']]['size']): pick[o['ch']] = o
    for group in TOGETHER.get(face, []):
        s_ = next(s_ for s_ in srcs if all(any(o['ch'] == c and o['size'] == s_ for o in occ) for c in group))
        for o in occ:
            if o['ch'] in group and o['size'] == s_: pick[o['ch']] = o
    for ch, s_ in PREFER.get(face, {}).items():
        if s_ not in srcs:
            # a size not drawn from otherwise: scaled to the first size over the characters both show
            if s_ not in sc:
                k = lambda z: UPM / R.em_px(z)
                ext = lambda z: {o['ch']: ((o['x1'] - o['x0']) * k(z), (o['y1'] - o['y0']) * k(z))
                                 for o in data['occ'] if o['size'] == z}
                a_, b_ = ext(srcs[0]), ext(s_); sh = [c for c in a_ if c in b_]
                sc[s_] = tuple(float(np.median([a_[c][i] / b_[c][i] for c in sh])) * sc[srcs[0]][i] for i in (0, 1))
            pick[ch] = next(o for o in data['occ'] if o['ch'] == ch and o['size'] == s_)
            continue
        pick[ch] = next(o for o in occ if o['ch'] == ch and o['size'] == s_)
    for ch, li in PREFER_LINE.get(face, {}).items():
        pick[ch] = next(o for o in occ if o['ch'] == ch and o['line'] == li)
    thin, thinned = {}, {}
    if face in MATCH_STEMS:
        st_ = stems(occ, sc)
        thin = {s_: max(0.0, w - st_[srcs[0]]) for s_, w in st_.items()}
        print('   stems:', ', '.join(f'{s_} pt {w:.0f}' for s_, w in sorted(st_.items(), reverse=True)),
              '(thinned to the first)')
    glyphs, ink_w = {}, {}
    for ch, o in pick.items():
        # (punctuation by half: a dot thinned as much as a stem would shrink to a speck)
        t_ = thin.get(o['size'], 0.0) * (0.5 if ch in ',.:;-!?’' else 1.0)
        t_ += CHAR_THIN.get(face, {}).get(ch, 0)
        thinned[ch] = t_ if t_ >= 1 else 0.0
        glyphs[gname(ch)] = outline(o, paper, solid, face, sc[o['size']], thinned[ch])
        ink_w[ch] = (o['x1'] - o['x0']) * UPM / R.em_px(o['size']) * sc[o['size']][0]
    for ch, deg in ROTATE.get(face, {}).items():
        if gname(ch) in glyphs: glyphs[gname(ch)] = rotated(glyphs[gname(ch)], deg)
    if len(srcs) > 1:
        print('   from:', ', '.join(f"{s_} pt {''.join(c for c, o in pick.items() if o['size'] == s_)}" for s_ in srcs))
    # levelled: each letter and figure onto its class's line (the prints sit a unit or two off)
    chars = {gname(ch): ch for ch in pick}
    # (characters left where they print: Caslon Old Face's figures, whose 1 2 0 stand at the x-height, 3 4 5 7 9 hang
    # and 6 8 rise, unlike the old-style figures level() knows, whose 2 is as tall as 6 and 8 and whose 4 doesn't hang)
    moved = level(glyphs, lambda ch: gname(ch) if ch not in UNLEVELLED.get(face, '') else None)
    # (but those figures' feet that stand on the line squared to it: 1 and 2 flat, 0 6 8 round, by o c e s's overshoot)
    if face in SQUARED:
        over = np.median([bounds(glyphs[gname(c)])[1] for c in 'oces' if gname(c) in glyphs])
        for c in '12068':
            if c in SQUARED[face] and gname(c) in glyphs:
                dy = (0 if c in '12' else over) - bounds(glyphs[gname(c)])[1]
                glyphs[gname(c)] = shift(glyphs[gname(c)], 0, dy); moved[c] = dy
    print('   levelled:', ' '.join(f'{c}{d:+.0f}' for c, d in moved.items() if abs(d) >= 3))
    if len(srcs) > 1:
        # a flat-topped capital from another size than the first, stretched upward to the first size's capitals'
        # height (Modern No. 20's 30 point line prints its V to Z some 10 units short of its R to U; its 14 point
        # Z stands as tall as its other capitals)
        caps = [bounds(glyphs[gname(c)])[3] for c in FLAT_CAPS if c in pick and pick[c]['size'] == srcs[0]]
        if caps:
            cap = float(np.median(caps)); grown = []
            for c in FLAT_CAPS:
                if c in pick and pick[c]['size'] != srcs[0]:
                    n = gname(c); top = bounds(glyphs[n])[3]
                    if 0.95 * cap < top < cap - 3:
                        glyphs[n] = stretched(glyphs[n], cap / top); grown.append(f'{c}+{cap - top:.0f}')
            if grown: print('   to the capitals\' height:', ' '.join(grown))
    # a character scaled upward (or down) from the baseline to a set top: another character's, or so many units
    fit = []
    for c, to in FIT_HEIGHT.get(face, {}).items():
        if gname(c) in glyphs:
            top = bounds(glyphs[gname(c)])[3]
            want = bounds(glyphs[gname(to)])[3] if isinstance(to, str) else to
            glyphs[gname(c)] = stretched(glyphs[gname(c)], want / top); fit.append(f'{c}{want - top:+.0f}')
    if fit: print('   fitted to height:', ' '.join(fit))
    # (Caslon Old Face Italic's swashes, each set between plain letters, their sides their own gaps': a swash R's
    # tail, reaching under the S after it, is the R's and not the S's)
    sb = spacing(occ + also, ink_w, sc, TRACK_FROM.get(face, srcs[0]), free=set(SWASH) if face in FREE_SWASH else (),
                 symmetric=SYMMETRIC_MORE.get(face, ''), own=OWN_TRACKING.get(face, ()))
    for a, b in SAME_SIDES.get(face, {}).items():
        if a in sb and b in sb: sb[a] = sb[b]
    for (side, c), d in SIDE_ADJUST.get(face, {}).items():
        if c in sb: sb[c] = (sb[c][0] + d, sb[c][1]) if side == 'L' else (sb[c][0], sb[c][1] + d)
    if face in CENTRED_FIGURES:
        for c in '1234567890':
            if c in sb: sb[c] = ((sb[c][0] + sb[c][1]) / 2,) * 2
    adv = {}
    for n, ch in chars.items():
        x0 = bounds(glyphs[n])[0]
        l, r = sb[ch]
        glyphs[n] = shift(glyphs[n], l + thinned.get(ch, 0.0) / 2 - x0)
        adv[n] = int(round(l + ink_w[ch] + r))
    # the closing parenthesis and bracket: the opening ones turned (the book shows only those, but for Bodoni
    # Italic's closing parenthesis); the opening single quote: the closing one turned; the closing double quote: the
    # opening one turned (Bodoni Italic's page shows only that)
    # Bodoni Italic's page shows no single quote: its opening one is the opening double quote's left mark, set with
    # the double quote's bearings, and the closing one that turned
    # Caslon Old Face's page shows no quote: its closing single quote (the apostrophe) is its comma raised to the
    # capitals' height, as the founders cast it, and its closing double quote two of them, half a mark apart
    if gname('’') not in glyphs and gname('“') not in glyphs and ',' in ink_w and 'H' in ink_w:
        bx = bounds(glyphs[gname(',')]); dy = bounds(glyphs['H'])[3] - bx[3]
        up = shift(glyphs[gname(',')], 0, dy)
        glyphs[gname('’')] = up; chars[gname('’')] = '’'; adv[gname('’')] = adv[gname(',')]
        step = (bx[2] - bx[0]) * 1.5
        glyphs[gname('”')] = up + shift(up, step); chars[gname('”')] = '”'
        adv[gname('”')] = int(round(adv[gname(',')] + step))
    q = gname('“')
    if q in glyphs and gname('‘') not in glyphs and gname('’') not in glyphs:
        cs = sorted(glyphs[q], key=lambda c: bounds([c])[0])
        mid = (bounds(glyphs[q])[0] + bounds(glyphs[q])[2]) / 2
        left = [c for c in cs if (bounds([c])[0] + bounds([c])[2]) / 2 < mid]
        right = [c for c in cs if (bounds([c])[0] + bounds([c])[2]) / 2 >= mid]
        if left and right:
            glyphs[gname('‘')] = left; chars[gname('‘')] = '‘'
            adv[gname('‘')] = int(round(adv[q] - (bounds(right)[0] - bounds(left)[0])))
    # a character raised or lowered to set its top level with another's: Cheltenham's j, cast to print a little
    # lower than its i at every size (by 0.06 em at 30 point)
    for a, b in ALIGN_TOP.get(face, {}).items():
        if gname(a) in glyphs and gname(b) in glyphs:
            glyphs[gname(a)] = shift(glyphs[gname(a)], 0, bounds(glyphs[gname(b)])[3] - bounds(glyphs[gname(a)])[3])
    # Granby Light Italic's page shows its quotes only singly, and no full stop: each double quote two of the single,
    # set apart as the page's closing pair, and the full stop the colon's lower dot, on the colon's body
    for one, two in (('‘', '“'), ('’', '”')):
        if gname(one) in glyphs and gname(two) not in glyphs:
            m = glyphs[gname(one)]; bx = bounds(m); step = (bx[2] - bx[0]) * 1.5
            glyphs[gname(two)] = m + shift(m, step); chars[gname(two)] = two
            adv[gname(two)] = int(round(adv[gname(one)] + step))
    if gname('.') not in glyphs and gname(':') in glyphs:
        cs = glyphs[gname(':')]; mid = (bounds(cs)[1] + bounds(cs)[3]) / 2
        glyphs[gname('.')] = [c for c in cs if (bounds([c])[1] + bounds([c])[3]) / 2 < mid]
        chars[gname('.')] = '.'; adv[gname('.')] = adv[gname(':')]
    for a, b in (('(', ')'), ('[', ']'), ('’', '‘'), ('‘', '’'), ('“', '”'), ('”', '“')):
        if gname(a) in glyphs and gname(b) not in glyphs:
            p = glyphs[gname(a)]; bx = bounds(p)
            glyphs[gname(b)] = turned(p, adv[gname(a)] / 2, (bx[1] + bx[3]) / 2); adv[gname(b)] = adv[gname(a)]
            chars[gname(b)] = b
    # a typewriter's face, every character on one width: the pitch, the median step from one print's middle to the
    # next's in the same word, and each character's ink centred on it
    if face in MONO:
        steps = []
        for a_, b_ in zip(occ, occ[1:]):
            if a_['line'] == b_['line'] and a_['word'] == b_['word'] and b_['x0'] > a_['x0']:
                steps.append(((b_['x0'] + b_['x1']) - (a_['x0'] + a_['x1'])) / 2 * UPM / R.em_px(a_['size']) * sc[a_['size']][0])
        pitch = int(round(float(np.median(steps))))
        print(f'   pitch: {pitch} units, from {len(steps)} steps')
        for n in glyphs:
            bx = bounds(glyphs[n]); glyphs[n] = shift(glyphs[n], pitch / 2 - (bx[0] + bx[2]) / 2); adv[n] = pitch
    # an italic, read upright, turned back to its slant: each point moved right by its height times the slant's
    # tangent (the baseline, and so the sorts' origins and widths, stay where they are)
    if data.get('shear'):
        t = data['shear'][0]
        for n in glyphs:
            glyphs[n] = [[(sg[0],) + tuple((q[0] + q[1] * t, q[1]) for q in sg[1:]) for sg in c] for c in glyphs[n]]
    glyphs['space'] = []; adv['space'] = 250                  # (a quarter of an em, a middling word space)
    if face in MONO: adv['space'] = pitch
    glyphs['.notdef'] = [[('L', (100, 0), (100, 700)), ('L', (100, 700), (500, 700)), ('L', (500, 700), (500, 0)),
                          ('L', (500, 0), (100, 0))]]
    adv['.notdef'] = 600
    if face in MONO: adv['.notdef'] = pitch
    # (the c-t ligature only by dlig, the swashes by swsh and salt: their private-use characters are only the page's)
    cmap = {ord(ch): n for n, ch in chars.items() if not 0xE000 <= ord(ch) < 0xF900}
    cmap[ord(' ')] = 'space'; cmap[0xA0] = 'space'
    if gname('’') in glyphs: cmap[ord("'")] = gname('’')
    # a face of capitals only (Elongated Sans Serifs): its capitals also stand for the lowercase, as a titling face's
    # do, and its x-height is its cap height
    caps_only = not any(gname(c) in glyphs for c in 'abcdefghijklmnopqrstuvwxyz')
    if caps_only:
        for lc in 'abcdefghijklmnopqrstuvwxyzæœ':
            if gname(lc.upper()) in glyphs: cmap[ord(lc)] = gname(lc.upper())
    box = lambda ch: bounds(glyphs[gname(ch)])
    info = dict(cap=float(np.median([box(c)[3] for c in 'HIEFLT'])))
    info['xh'] = info['cap'] if caps_only else float(np.median([box(c)[3] for c in 'xzvw']))
    info['scales'] = {int(k): tuple(float(x) for x in v) for k, v in sc.items()}
    return glyphs, adv, cmap, info


FEA = """languagesystem DFLT dflt;
languagesystem latn dflt;
feature liga {{ {liga} }} liga;
feature dlig {{ {dlig} }} dlig;
feature lnum {{ {lnum} }} lnum;
feature swsh {{ {swsh} }} swsh;
feature salt {{ {swsh} }} salt;
feature kern {{ {kern} }} kern;
"""


def font(face, otf=True, data=None):
    glyphs, adv, cmap, info = data or build(face)
    family = 'SB ' + NAMES[face]; style = STYLE.get(face, 'Regular'); full = full_name(face)
    italic = 'Italic' in style; bold = 'Bold' in style
    psname = psname_of(face)
    VERSION = VERSIONS[face]
    order = ['.notdef', 'space'] + sorted(n for n in glyphs if n not in ('.notdef', 'space'))
    fb = FontBuilder(UPM, isTTF=not otf)
    fb.setupGlyphOrder(order)
    fb.setupCharacterMap(cmap)
    if otf:
        cs = {}
        for n in order:
            pen = T2CharStringPen(adv[n], None); draw(ReverseContourPen(pen), glyphs[n]); cs[n] = pen.getCharString()
        fb.setupCFF(psname, {'FullName': full, 'FamilyName': family, 'Weight': 'Regular'}, cs, {})
    else:
        gl = {}
        for n in order:
            pen = TTGlyphPen(None); draw(pen, glyphs[n], quad=True); gl[n] = pen.glyph()
        fb.setupGlyf(gl)
    lsb = {}; ymax = 0; ymin = 0
    for n in order:
        bp = BoundsPen(None); draw(bp, glyphs[n], quad=not otf)
        lsb[n] = int(np.floor(bp.bounds[0])) if bp.bounds else 0
        if bp.bounds: ymin = min(ymin, bp.bounds[1]); ymax = max(ymax, bp.bounds[3])
    fb.setupHorizontalMetrics({n: (adv[n], lsb[n]) for n in order})
    # the line: the body, an em, as the type is cast; the descent to the lowest descender
    # (a face of capitals only: the Q's tail and the comma, its lowest)
    desc = int(np.floor(min(bounds(glyphs[gname(c)])[1] for c in ('gjpqy' if gname('g') in glyphs else 'Q,;') if gname(c) in glyphs))) - 10
    asc = UPM + desc
    # (or, where a glyph rises higher, its top: an app clips a glyph at the ascent, and Grotesque No. 7's capitals, cast
    # on nearly the whole body, rise above an em over its Q's tail)
    asc = max(asc, int(np.ceil(ymax)))
    fb.setupHorizontalHeader(ascent=asc, descent=desc, lineGap=0)
    fb.setupNameTable({
        'familyName': family, 'styleName': style,
        'uniqueFontIdentifier': f'{psname};{VERSION}', 'fullName': full,
        'psName': psname, 'version': f'Version {VERSION}',
        'copyright': "Traced from Stephenson Blake's 1959 Specimens of Printing Types.",
        'description': f"A revival of Stephenson Blake's foundry type {NAMES[face]}{' ' + style if style != 'Regular' else ''}, "
                       f"traced from its {sizes_text(face)}.",
    })
    fb.setupOS2(sTypoAscender=asc, sTypoDescender=desc, sTypoLineGap=0,
                usWinAscent=int(np.ceil(max(ymax, asc))), usWinDescent=int(np.ceil(max(-ymin, -desc))),
                sxHeight=int(round(info['xh'])), sCapHeight=int(round(info['cap'])), usWeightClass=700 if bold else 400,
                achVendID='NONE', fsType=0, fsSelection=(0x01 * italic | 0x20 * bold or 0x40) | 0x80, version=4)
    fb.setupPost(isFixedPitch=int(face in MONO), italicAngle=-S.FACES[face].get('slant', 0))
    fb.font['head'].macStyle = 2 * italic | 1 * bold
    fb.font['head'].fontRevision = float(VERSION)
    have = set(order)
    lig = lambda lc: f'sub {" ".join(gname(c) for c in lc)} by {gname(next(k for k, v in LIGATURE.items() if v == lc))};'
    liga = ' '.join(lig(s) for s in ('ffi', 'ffl', 'ff', 'fi', 'fl')
                    if gname(next(k for k, v in LIGATURE.items() if v == s)) in have)
    dlig = ' '.join(lig(s) for s in ('ct', 'st', 'QU', 'Qu') if gname(next(k for k, v in LIGATURE.items() if v == s)) in have)
    # the long s's ligatures, wanted wherever a long s is set
    liga = ' '.join(lig(s) for s in ('ſſi', 'ſſl', 'ſb', 'ſh', 'ſi', 'ſk', 'ſl', 'ſt')
                    if gname(next(k for k, v in LIGATURE.items() if v == s)) in have) + ' ' + liga
    lnum = ' '.join(f'sub {gname(d)} by {gname(v)};' for d, v in S.LINING.items() if gname(v) in have)
    swsh = ' '.join(f'sub {n[:-5]} by {n};' for n in sorted(have) if n.endswith('.swsh'))
    kern = ' '.join(f'pos {gname(a)} [{" ".join(gname(c) for c in bs if gname(c) in have)}] {v};'
                    for (a, bs), v in KERN.get(face, {}).items() if gname(a) in have)
    addOpenTypeFeaturesFromString(fb.font, FEA.format(liga=liga, dlig=dlig, swsh=swsh, lnum=lnum, kern=kern))
    d = os.path.join(ROOT, 'fonts', 'otf' if otf else 'ttf')
    os.makedirs(d, exist_ok=True)
    path = os.path.join(d, f'{psname}.{"otf" if otf else "ttf"}')
    fb.save(path)
    if not otf: autohint(path)
    print('  wrote', os.path.relpath(path, ROOT), len(order), 'glyphs')


if __name__ == '__main__':
    p = os.path.join(BUILD, 'fonts.json')
    infos = json.load(open(p)) if os.path.exists(p) else {}
    for face in [a for a in sys.argv[1:] if a in VERSIONS] or list(VERSIONS):
        data = build(face)
        pickle.dump(data, open(os.path.join(BUILD, f'glyphs-{face}.pkl'), 'wb'))
        font(face, True, data); font(face, False, data)
        infos[face] = dict(cap=data[3]['cap'], xh=data[3]['xh'], size=SIZE[face])
    json.dump(infos, open(p, 'w'), indent=1)
