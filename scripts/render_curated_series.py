from __future__ import annotations

import argparse
import json
import re
import subprocess
from collections import Counter
from pathlib import Path
from typing import Any

import hierarchy_utils
import mc_resolution
import resolve_series_roots


DEFAULT_INPUT_DIR = "data/entries/curation"
DEFAULT_IDS = [
    "04-04",
    "02-01",
    "02-32",
    "02-25",
    "03-32",
    "38-03",
    "04-30",
    "03-49",
    "03-57",
    "03-65",
    "04-02",
    "04-12",
    "12-01",
    "05-16",
    "07-14",
    "08-14",
    "08-19",
    "12-10",
    "12-19",
    "04-26",
    "04-29",
    "12-08",
    "12-25",
    "11-12",
    "13-22",
    "13-47",
    "13-45",
    "38-16",
    "14-14",
    "14-18",
    "16-15",
    "16-20",
    "16-01",
    "16-13",
    "16-14",
    "26-38",
    "27-08",
    "32-16",
    "33-30",
    "24-21",
    "24-23",
    "24-58",
    "25-15",
    "25-17",
    "25-19",
    "26-06",
    "26-27",
    "26-14",
    "26-15",
    "26-29",
    "28-05",
    "28-11",
    "28-15",
    "29-41",
    "24-01",
    "09-01",
    "09-25",
    "09-17",
    "16-06",
    "16-10",
    "16-39",
    "16-33",
    "03-38",
    "13-32",
    "07-25",
    "07-29",
    "07-08",
    "07-12",
    "04-61",
    "10-39",
    "16-24",
    "24-41",
    "24-54",
    "31-20",
    "33-02",
    "33-05",
    "37-01",
    "02-40",
    "09-19",
    "10-35",
    "13-76",
    "16-03",
    "25-02",
    "29-01",
    "29-09",
    "30-14",
    "31-02",
    "32-05",
    "32-08",
    "36-12",
    "03-43",
    "09-29",
    "13-36",
    "33-15",
    "33-36",
    "34-17",
    "34-23",
    "32-40",
    "35-21",
    "16-21",
    "26-05",
    "31-16",
    "36-06",
    "36-14",
    "38-11",
    "02-31",
    "03-39",
    "09-11",
    "10-37",
    "13-72",
    "17-05",
    "17-07",
    "25-12",
    "28-01",
    "29-11",
    "30-01",
    "33-13",
    "34-13",
    "36-11",
    "38-05",
    "02-17",
    "03-26",
    "03-48",
    "05-33",
    "06-13",
    "07-03",
    "07-11",
    "08-12",
    "11-21",
    "16-31",
    "19-02",
    "19-09",
    "23-07",
    "23-27",
    "24-47",
    "25-24",
    "25-25",
    "25-31",
    "29-15",
    "29-17",
    "32-38",
    "32-26",
    "35-03",
    "36-07",
    "38-14",
    "02-38",
    "03-24",
    "03-42",
    "04-05",
    "04-17",
    "01-57",
    "19-04",
    "19-22",
    "03-23",
    "01-18",
    "01-42",
    "01-62",
    "19-01",
    "19-06",
    "19-21",
    "13-03",
    "13-30",
    "16-30",
    "18-09",
    "21-31",
    "35-10",
    "36-05",
    "34-18",
    "09-09",
    "22-13",
    "37-16",
    "01-38",
    "01-19",
    "19-18",
    "04-45",
    "05-06",
    "12-03",
    "25-11",
    "33-29",
    "18-18",
    "21-01",
    "01-01",
    "01-51",
    "01-43",
    "22-01",
    "22-03",
    "23-17",
    "38-25",
    "38-28",
    "03-10",
    "03-01",
    "03-35",
    "04-15",
    "04-21",
    "04-35",
    "06-05",
    "06-19",
    "06-20",
    "13-73",
    "13-57",
    "14-02",
    "14-22",
    "07-20",
    "16-02",
    "24-56",
    "27-04",
    "30-02",
    "36-18",
    "17-08",
    "22-05",
    "21-26",
    "37-15",
    "03-12",
    "36-26",
    "11-15",
    "37-08",
    "12-15",
    "24-49",
    "34-24",
    "34-26",
    "22-02",
    "02-08",
    "30-11",
    "37-02",
    "33-25",
    "33-20",
    "03-16",
    "05-12",
    "24-35",
    "27-02",
    "32-33",
    "23-10",
    "03-20",
    "04-40",
    "13-08",
    "38-18",
    "26-24",
    "26-39",
    "36-01",
    "02-23",
    "05-10",
    "21-25",
    "37-19",
    "04-41",
    "06-09",
    "23-03",
    "11-13",
    "24-11",
    "14-23",
    "09-04",
    "01-09",
    "07-21",
    "06-10",
    "29-42",
    "02-22",
    "20-02",
    "25-28",
    "29-33",
    "05-13",
    "36-22",
    "23-05",
    "32-09",
    "21-12",
    "20-18",
    "23-20",
    "24-12",
    "29-13",
    "38-07",
    "30-21",
    "02-02",
    "13-16",
    "26-09",
    "34-12",
    "16-41",
    "04-23",
    "34-15",
    "35-12",
    "13-27",
    "15-09",
    "25-38",
    "33-01",
    "26-28",
    "11-06",
    "04-13",
    "34-16",
    "31-17",
    "32-22",
    "34-21",
    "06-17",
    "09-03",
    "09-10",
    "11-23",
    "15-06",
    "32-10",
    "24-08",
    "27-06",
    "34-11",
    "34-30",
    "03-31",
    "04-49",
    "32-01",
    "12-09",
    "26-17",
    "11-14",
    "32-07",
    "04-38",
    "34-14",
    "13-48",
    "24-30",
    "25-20",
    "29-08",
    "31-09",
    "12-05",
    "17-06",
    "24-05",
    "04-53",
    "21-24",
    "04-34",
    "09-02",
    "11-17",
    "24-17",
    "26-25",
    "16-07",
    "13-60",
    "03-03",
    "03-14",
    "03-61",
    "04-52",
    "33-35",
    "34-20",
    "13-50",
    "14-03",
    "02-06",
    "03-55",
    "11-22",
    "26-19",
    "09-30",
    "12-22",
    "13-55",
    "14-08",
    "21-30",
    "21-28",
    "24-22",
    "29-26",
    "32-31",
    "32-32",
    "03-34",
    "28-04",
    "04-47",
    "05-21",
    "06-23",
    "08-02",
    "09-12",
    "09-26",
    "01-20",
    "01-46",
    "01-47",
    "02-10",
    "02-13",
    "03-02",
    "02-12",
    "02-14",
    "02-16",
    "02-18",
    "02-24",
    "02-26",
    "01-40",
    "01-41",
    "02-03",
    "02-04",
    "02-05",
    "02-09",
    "02-11",
    "02-15",
    "02-19",
    "02-20",
    "02-21",
    "02-28",
    "02-29",
    "02-33",
    "02-34",
    "02-35",
    "02-37",
    "02-39",
    "03-05",
    "03-06",
    "03-09",
    "03-13",
    "03-15",
    "03-19",
    "03-21",
    "03-27",
    "03-28",
    "03-29",
    "03-33",
    "03-36",
    "03-37",
    "03-40",
    "03-41",
    "03-45",
    "03-46",
    "03-47",
    "03-52",
    "03-54",
    "03-58",
    "03-60",
    "03-62",
    "03-63",
    "02-36",
    "03-04",
    "03-07",
    "03-08",
    "03-11",
    "03-17",
    "03-18",
    "03-22",
    "03-44",
    "03-59",
    "03-68",
    "04-01",
    "03-64",
    "03-67",
    "03-69",
    "04-03",
    "04-06",
    "04-07",
    "04-09",
    "04-14",
    "04-16",
    "04-18",
    "04-24",
    "04-25",
    "04-27",
    "04-28",
    "04-31",
    "04-32",
    "04-42",
    "04-43",
    "04-37",
    "04-44",
    "04-48",
    "04-51",
    "04-55",
    "04-56",
    "04-57",
    "04-62",
    "04-63",
    "04-65",
    "04-66",
    "05-01",
    "05-11",
    "05-14",
    "05-15",
    "05-17",
    "05-18",
    "05-20",
    "05-23",
    "05-24",
    "05-28",
    "05-29",
    "05-30",
    "05-31",
    "05-02",
    "05-03",
    "05-04",
    "05-05",
    "05-07",
    "05-09",
    "20-01",
    "20-03",
    "20-13",
    "20-16",
    "21-19",
    "21-23",
    "22-10",
    "24-02",
    "24-39",
    "25-01",
    "25-14",
    "34-01",
    "38-04",
    "02-27",
    "05-25",
    "05-26",
    "05-32",
    "05-34",
    "05-36",
    "05-38",
    "04-33",
    "05-19",
    "05-27",
    "05-35",
    "05-37",
    "06-11",
    "06-01",
    "06-06",
    "06-12",
    "06-15",
    "06-16",
    "06-18",
    "04-11",
    "04-19",
    "04-22",
    "06-21",
    "06-24",
    "07-24",
    "07-05",
    "07-07",
    "07-10",
    "08-01",
    "08-11",
    "09-32",
    "04-10",
    "05-39",
    "06-03",
    "06-04",
    "06-14",
    "07-16",
    "07-19",
    "07-33",
    "09-06",
    "08-15",
    "09-23",
    "09-27",
    "07-13",
    "07-26",
    "07-27",
    "07-28",
    "08-05",
    "08-08",
    "08-03",
    "08-22",
    "03-25",
    "03-30",
    "03-50",
    "03-56",
    "03-66",
    "04-08",
    "04-36",
    "04-39",
    "04-50",
    "04-54",
    "04-58",
    "04-59",
    "06-02",
    "07-02",
    "07-04",
    "07-06",
    "07-09",
    "07-15",
    "07-18",
    "07-22",
    "07-23",
    "07-31",
    "08-07",
    "08-16",
    "08-21",
    "08-24",
    "09-13",
    "09-24",
    "10-14",
    "10-15",
    "10-17",
    "10-20",
    "10-25",
    "10-28",
    "10-30",
    "10-31",
    "10-32",
    "10-34",
    "10-36",
    "10-38",
    "10-40",
    "11-05",
    "11-07",
    "11-08",
    "11-09",
    "11-10",
    "11-11",
    "11-16",
    "11-18",
    "11-19",
    "11-20",
    "11-24",
    "12-02",
    "12-07",
    "12-11",
    "12-12",
    "12-13",
    "12-14",
    "12-16",
    "12-18",
    "12-20",
    "12-21",
    "12-23",
    "12-24",
    "12-26",
    "12-27",
    "13-01",
    "13-02",
    "13-04",
    "13-05",
    "13-06",
    "13-07",
    "13-09",
    "13-10",
    "13-11",
    "13-12",
    "13-13",
    "13-14",
    "13-15",
    "13-17",
    "13-18",
    "13-19",
    "13-20",
    "13-21",
    "13-23",
    "13-24",
    "13-25",
    "13-31",
    "13-33",
    "13-34",
    "13-35",
    "13-37",
    "13-38",
    "13-39",
    "13-40",
    "13-41",
    "13-42",
    "13-43",
    "13-44",
    "13-46",
    "13-51",
    "13-52",
    "13-53",
    "13-54",
    "13-56",
    "13-58",
    "13-59",
    "13-61",
    "13-62",
    "13-64",
    "13-65",
    "13-66",
    "13-67",
    "13-68",
    "13-69",
    "13-70",
    "13-71",
    "13-74",
    "13-75",
    "13-77",
    "13-78",
    "14-04",
    "14-05",
    "14-06",
    "14-07",
    "14-09",
    "14-10",
    "14-11",
    "14-12",
    "14-13",
    "14-15",
    "14-16",
    "14-17",
    "14-19",
    "14-20",
    "14-21",
    "14-24",
    "14-25",
    "15-01",
    "15-02",
    "15-03",
    "15-04",
    "15-05",
    "15-07",
    "15-08",
    "15-10",
    "15-11",
    "15-12",
    "15-13",
    "15-14",
    "15-15",
    "16-08",
    "16-09",
    "16-11",
    "16-12",
    "16-16",
    "16-17",
    "16-18",
    "16-19",
    "16-22",
    "16-23",
    "16-26",
    "16-27",
    "16-28",
    "16-29",
    "16-32",
    "16-34",
    "16-35",
    "16-36",
    "16-37",
    "16-38",
    "16-40",
    "16-42",
    "16-43",
    "16-44",
    "16-45",
    "17-01",
    "17-02",
    "17-03",
    "17-09",
    "17-11",
    "17-12",
    "17-13",
    "17-14",
    "17-15",
    "17-16",
    "18-02",
    "18-10",
    "18-12",
    "18-17",
    "18-19",
    "19-03",
    "19-10",
    "19-19",
    "19-23",
    "20-04",
    "20-05",
    "20-06",
    "20-07",
    "20-08",
    "20-09",
    "20-10",
    "20-11",
    "20-12",
    "20-14",
    "20-15",
    "20-17",
    "20-19",
    "21-02",
    "21-03",
    "21-04",
    "21-05",
    "21-06",
    "21-07",
    "21-08",
    "21-09",
    "21-10",
    "21-11",
    "21-13",
    "21-14",
    "21-15",
    "21-16",
    "21-17",
    "21-18",
    "21-20",
    "21-21",
    "21-22",
    "21-27",
    "21-29",
    "21-33",
    "21-34",
    "21-35",
    "21-36",
    "21-37",
    "21-38",
    "22-04",
    "22-06",
    "22-07",
    "22-08",
    "22-09",
    "22-11",
    "22-12",
    "22-14",
    "22-16",
    "22-17",
    "22-18",
    "05-08",
    "08-09",
    "08-10",
    "10-21",
    "10-26",
    "09-28",
    "09-15",
    "09-16",
    "09-18",
    "09-20",
    "09-22",
    "09-33",
    "09-05",
    "09-07",
    "09-08",
    "09-14",
    "09-21",
    "09-31",
    "04-20",
    "06-22",
    "08-04",
    "08-13",
    "08-17",
    "08-18",
    "22-19",
    "23-01",
    "23-02",
    "23-04",
    "23-06",
    "23-08",
    "23-09",
    "23-11",
    "23-12",
    "23-13",
    "23-14",
    "23-15",
    "23-16",
    "23-18",
    "23-19",
    "23-21",
    "23-22",
    "23-23",
    "23-24",
    "23-25",
    "23-26",
    "23-28",
    "23-29",
    "23-31",
    "23-32",
    "24-03",
    "24-07",
    "24-09",
    "24-10",
    "24-13",
    "24-14",
    "24-15",
    "24-16",
    "24-18",
    "24-19",
    "24-20",
    "24-24",
    "24-25",
    "24-26",
    "24-27",
    "24-28",
    "24-29",
    "24-31",
    "24-32",
    "24-33",
    "24-34",
    "24-36",
    "24-37",
    "24-38",
    "24-40",
    "24-42",
    "24-43",
    "24-44",
    "24-45",
    "24-46",
    "24-48",
    "24-50",
    "24-51",
    "24-52",
    "24-53",
    "24-55",
    "24-57",
    "25-03",
    "25-05",
    "25-06",
    "25-07",
    "25-08",
    "25-09",
    "25-10",
    "25-13",
    "25-16",
    "25-18",
    "25-21",
    "25-22",
    "25-23",
    "25-26",
    "25-27",
    "25-29",
    "25-30",
    "25-32",
    "25-33",
    "25-34",
    "25-35",
    "25-36",
    "25-37",
    "25-39",
    "25-40",
    "25-41",
    "25-42",
    "25-43",
    "25-44",
    "26-01",
    "26-02",
    "26-03",
    "26-04",
    "26-07",
    "26-08",
    "26-10",
    "26-11",
    "26-12",
    "26-13",
    "26-16",
    "26-18",
    "26-20",
    "26-21",
    "26-22",
    "26-23",
    "26-26",
    "26-30",
    "26-31",
    "26-32",
    "26-33",
    "26-34",
    "26-35",
    "26-36",
    "26-37",
    "27-01",
    "27-03",
    "27-05",
    "27-07",
    "27-09",
    "27-10",
    "27-11",
    "27-12",
    "27-13",
    "27-14",
    "27-15",
    "27-16",
    "27-17",
    "27-18",
    "27-19",
    "27-20",
    "28-02",
    "28-03",
    "28-06",
    "28-07",
    "28-08",
    "28-09",
    "28-10",
    "28-12",
    "28-13",
    "28-14",
    "28-16",
    "28-17",
    "28-18",
    "28-19",
    "28-20",
    "29-02",
    "29-03",
    "29-04",
    "29-06",
    "29-07",
    "29-10",
    "29-12",
    "29-14",
    "29-16",
    "29-18",
    "29-19",
    "29-20",
    "29-21",
    "29-22",
    "29-23",
    "29-24",
    "29-25",
    "29-27",
    "29-28",
    "29-29",
    "29-30",
    "29-31",
    "29-32",
    "29-34",
    "29-35",
    "29-36",
    "29-37",
    "29-38",
    "29-39",
    "29-43",
    "29-44",
    "30-03",
    "30-04",
    "30-05",
    "30-06",
    "30-07",
    "30-08",
    "30-09",
    "30-10",
    "30-12",
    "30-13",
    "30-16",
    "30-17",
    "30-18",
    "30-19",
    "30-20",
    "30-22",
    "31-01",
    "31-03",
    "31-04",
    "31-05",
    "31-06",
    "31-07",
    "31-08",
    "31-10",
    "31-11",
    "31-12",
    "31-14",
    "31-15",
    "31-18",
    "31-19",
    "31-21",
    "31-22",
    "31-23",
    "31-24",
    "32-02",
    "32-03",
    "32-04",
    "32-06",
    "32-11",
    "32-12",
    "32-13",
    "32-14",
    "32-15",
    "32-17",
    "32-18",
    "32-19",
    "32-20",
    "32-21",
    "32-23",
    "32-24",
    "32-25",
    "32-27",
    "32-28",
    "32-29",
    "32-30",
    "32-34",
    "32-35",
    "32-36",
    "32-37",
    "32-39",
    "33-03",
    "33-04",
    "33-06",
    "33-07",
    "33-08",
    "33-09",
    "33-10",
    "33-11",
    "33-12",
    "33-14",
    "33-16",
    "33-17",
    "33-18",
    "33-19",
    "33-22",
    "33-23",
    "33-24",
    "33-26",
    "33-27",
    "33-28",
    "33-32",
    "33-33",
    "33-34",
    "34-02",
    "34-03",
    "34-04",
    "34-05",
    "34-06",
    "34-07",
    "34-08",
    "34-09",
    "34-10",
    "34-19",
    "34-22",
    "34-25",
    "34-27",
    "34-28",
    "34-29",
    "34-31",
    "34-32",
    "35-02",
    "35-04",
    "35-05",
    "35-06",
    "35-07",
    "35-09",
    "35-11",
    "35-13",
    "35-14",
    "35-15",
    "35-16",
    "35-17",
    "35-18",
    "35-19",
    "35-20",
    "36-02",
    "36-03",
    "36-04",
    "36-09",
    "36-10",
    "36-13",
    "36-16",
    "36-17",
    "36-19",
    "36-21",
    "36-23",
    "36-24",
    "36-25",
    "36-27",
    "37-03",
    "37-04",
    "37-05",
    "37-06",
    "37-07",
    "37-09",
    "37-10",
    "37-11",
    "37-12",
    "37-13",
    "37-14",
    "37-17",
    "37-18",
    "37-20",
    "37-21",
    "38-02",
    "38-06",
    "38-08",
    "38-09",
    "38-10",
    "38-12",
    "38-13",
    "38-15",
    "38-17",
    "38-19",
    "38-20",
    "38-21",
    "38-22",
    "38-23",
    "38-24",
    "38-26",
    "38-27",
    "38-29",
    "38-30",
    "38-31",
    "38-32",
]
DEFAULT_MAIN_TEX = "main.tex"
DEFAULT_SEMANTIC_JSON = "data/semantic_components/canonical_semantics.json"
DEFAULT_INTRODUCTION_SOURCE = "content/introduction.md"
DEFAULT_INTRODUCTION_OUTPUT = "build/generated_introduction.tex"
DEFAULT_OUTPUT = "build/generated_curated_series_sample.tex"
DEFAULT_PDF_OUTPUT = "build/generated_curated_series_sample.pdf"
DEFAULT_REPORT = "reports/generated_curated_series_sample.md"
DEFAULT_HEADING_REPORT = "reports/rhyme_section_headings.md"
DEFAULT_BS_RENDERING_OVERRIDES = "data/baxter_sagart/rendering_overrides.json"
DEFAULT_BS_RENDERING_REPORT = "reports/baxter_sagart_rendering_pilot.md"
DEFAULT_BS_DEDUP_AUDIT_REPORT = "reports/baxter_sagart_grouping_dedup_audit.md"
BOOK_TITLE = "A Chinese Historical Phonology Dictionary"
BOOK_SUBTITLE = "Curated Schuessler Series with Old Chinese Reconstructions"
BOOK_AUTHOR = "Nathan W. Hill"
BOOK_SHORT_TITLE = "Chinese Historical Phonology Dictionary"
BOOK_FRONTMATTER_VERSION = r"\today"
SEMANTIC_COMPONENTS_TITLE = "Semantic Component Abbreviations"
DICTIONARY_SECTION_TITLE = "Schuessler Series"
RHYME_LABEL_FALLBACK = "label unavailable"
RHYME_SECTION_SOURCE_PDFS = [
    Path("key references/Schuessler, Axel 2009/Schuessler 2009.pdf"),
    Path("key references/Schuessler, Axel 2009/Schuessler, Axel 2009 OCM+&LaterHanChin.pdf"),
]
RHYME_SECTION_FINAL_LABELS = {
    1: "*a",
    2: "*ak",
    3: "*aṅ",
    4: "*y",
    5: "*yk",
    6: "*yṅ",
    7: "*e",
    8: "*ek",
    9: "*eṅ",
    10: "*o",
    11: "*ok",
    12: "*oṅ",
    13: "*u",
    14: "*uk",
    15: "*uṅ",
    16: "*aw",
    17: "*ek",
    18: "*ay",
    19: "*oy",
    20: "*et",
    21: "*at",
    22: "*ot",
    23: "*en",
    24: "*an",
    25: "*on",
    26: "*iy",
    27: "*y",
    28: "*uy",
    29: "*it",
    30: "*ut",
    31: "*ut",
    32: "*in",
    33: "*yn",
    34: "*un",
    35: "*ap",
    36: "*am",
    37: "*yp",
    38: "*ym",
}
RHYME_SECTION_LABEL_NOTES = {
    4: "Schuessler OCR is garbled here; the section-wide OC evidence favors *y.",
    5: "Source OCR is noisy; the active section data cluster around *yk rather than the legacy hint.",
    6: "Source OCR is noisy; the active section data favor the *yṅ family.",
    16: "Schuessler's source heading is the *au family; the active section data lean toward Nathan-style *aw.",
    17: "The source page is noisy and broader than the active section data; OC evidence supports *ek more strongly than the old *auk hint.",
    19: "The hand-edited subsection hint `-ay` was rejected because the section-wide evidence points to *oy.",
    26: "The section is a mixed i/ai family; the broad Nathan-style label is *iy.",
    30: "Source OCR is unreliable here; the section-wide OC evidence favors *ut.",
    33: "The section splits between *yn and *yr; the source page and dominant evidence slightly favor *yn.",
    35: "The source family is ap/ep; the primary Nathan-style label is *ap.",
    36: "The source family is am/em; the primary Nathan-style label is *am.",
    37: "The source family is ap/ip; the primary Nathan-style label is *yp.",
    38: "The source family is am/im; the primary Nathan-style label is *ym.",
}
SCHUESSLER_RHYME_LABEL_HINTS = {
    1: "*-a",
    2: "*-ak",
    3: "*-aiJ",
    4: "*-\u0259",
    5: "*-gk",
    7: "*-e",
    8: "*-ek",
    9: "*-eiJ",
    10: "*-o",
    11: "*-oiJ *-ok *-o",
    12: "*-o\u014b",
    13: "*-u",
    14: "*-uk",
    15: "*-u\u014b",
    16: "*-auk *-uk",
    17: "*-auk",
    20: "*-et *-e(t)s",
    21: "*-at *-a(t)s",
    22: "*-on/*-wan *-ot/*-wat",
    23: "*-en *-et",
    24: "*-an *-at",
    25: "*-on *-wan",
    26: "*-i *-ai",
    27: "*-i",
    28: "*-ui *-wai",
    29: "*-it *-its *-is",
    30: "*-\u0259m *-\u0259t *-\u0259(t)s *-\u0259i",
    31: "*-ut *-u(t)s",
    32: "*-in *-\u0259n *-it *-\u0259t",
    33: "*-an *-at *-a(t)s *-\u0259i",
    34: "*-un *-w\u0259n",
    35: "*-ap *-op",
    36: "*-am *-om",
    37: "*-\u0259p *-ip",
    38: "*-\u0259m *-im",
}
COLUMN_GUARDRAIL_MACROS = [
    r"\newsavebox{\pilotentrybox}",
    r"\newlength{\pilotentrygap}",
    r"\setlength{\pilotentrygap}{0.75\baselineskip}",
    r"\makeatletter",
    r"\long\def\pilotentry#1{%",
    r"  \sbox{\pilotentrybox}{\begin{minipage}{\columnwidth}#1\end{minipage}}%",
    r"  \ifdim\pagetotal>\topskip",
    r"    \vspace{\pilotentrygap}",
    r"  \fi",
    r"  % Allow a long entry to flow across columns, including below a section heading.",
    r"  \ifdim\dimexpr\ht\pilotentrybox+\dp\pilotentrybox\relax>\dimexpr\textheight-5\baselineskip\relax",
    r"    \begingroup #1\par\endgroup",
    r"  \else",
    r"    \noindent\usebox{\pilotentrybox}\par",
    r"  \fi",
    r"}",
    r"\makeatother",
    r"% Baxter--Sagart grouping note: ragged-right, footnotesize, with vertical padding.",
    r"\newcommand{\baxtersagartnote}[1]{%",
    r"  \par\smallskip",
    r"  \begingroup",
    r"  \footnotesize\raggedright",
    r"  \emergencystretch=2em",
    r"  \noindent#1\par",
    r"  \endgroup",
    r"  \smallskip",
    r"}",
    r"% GSC entry hyperlink targets and links.",
    r"\newcommand{\gsctarget}[1]{\hypertarget{gsc-#1}{}}",
    r"\newcommand{\gsclink}[1]{\hyperlink{gsc-#1}{#1}}",
]
COLUMN_CONTEXT_PREFIXES = (
    r"\begin{multicols}",
    r"\begin{multicols*}",
    r"\begin{spacing}",
    r"\end{spacing}",
    r"\end{multicols}",
    r"\end{multicols*}",
)

BS_RENDERING_ALLOWED_STATUSES = {
    "provisional-safe-pilot",
    "confirmed-safe-pilot",
    "provisional-rendering-review",
}
BS_VISIBLE_GRAPH_RE = re.compile(
    r"[\u3400-\u4DBF\u4E00-\u9FFF\uF900-\uFAFF\U00020000-\U0002EBEF\U00030000-\U000323AF]"
)
BS_INCLUDEGRAPHICS_RE = re.compile(r"\\includegraphics(?:\[[^\]]*\])?\{(?P<path>[^}]+)\}")
BS_PARENCITE_RE = re.compile(r"\\parencite\s*(?:\[(?P<locator>[^\]]+)\])?\s*\{(?P<keys>[^}]+)\}")
BS_SOURCE_KEY_LABELS = {
    "schuessler-2009": "Sch. 2009",
    "baxter-sagart-2014": r"B\&S 2014",
}


def load_curated_entry(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def load_semantic_items(path: Path) -> dict[str, Any]:
    if not path.exists():
        return {"items": []}
    return json.loads(path.read_text(encoding="utf-8"))


def load_baxter_sagart_rendering_overrides(path: Path) -> dict[str, Any]:
    if not path.exists():
        return {"status": "unconfigured", "description": "No Baxter-Sagart rendering overrides found.", "merges": []}
    data = json.loads(path.read_text(encoding="utf-8"))
    merges = data.get("merges")
    if not isinstance(merges, list):
        data["merges"] = []
    return data


def entry_display_root(entry: dict[str, Any]) -> str:
    resolved_root_data = entry.get("resolved_series_root") or {}
    root = resolved_root_data.get("display_root") or resolved_root_data.get("root") or ""
    return normalize_public_root_surface(str(root))


SUBSCRIPT_DIGIT_CHARS = "₀₁₂₃₄₅₆₇₈₉"
SUBSCRIPT_DIGIT_TRANSLATION = str.maketrans("", "", SUBSCRIPT_DIGIT_CHARS)
SUBSCRIPT_SUFFIX_RE = re.compile(rf"([{SUBSCRIPT_DIGIT_CHARS}]+)$")
ENTRY_HEADING_FOOTNOTE_OVERRIDES = {
    "28-01": (
        r"For 鬼 (K.~569 / GSR~0569a), Schuessler flags this series to Intro.~5.2.3 "
        r"(pp.~46--47) and Rime~28 discussion (p.~316) for Div.~3/3 treatment of OCB medial *r. "
        r"Baxter--Sagart reconstruct 鬼 as *k-ʔujʔ and discuss the *k.ʔ- analysis in this context "
        r"(p.~151; note~79 on p.~391). The public root remains ʔuy here, while the prefixed *k- "
        r"is retained as comparative source evidence rather than rendered as the public series onset. "
        r"\parencite[151, 391 n.~79]{baxter-sagart-2014}; \parencite[46--47, 316]{schuessler-2009}"
    ),
}


def normalize_public_surface_token(surface: str, *, strip_member_ordinals: bool) -> str:
    normalized = surface.replace("ŋ", "ṅ")
    if strip_member_ordinals:
        normalized = normalized.translate(SUBSCRIPT_DIGIT_TRANSLATION)
    return normalized


def normalize_public_root_surface(root: str) -> str:
    cleaned = resolve_series_roots.sanitize_public_root(root) or ""
    return normalize_public_surface_token(cleaned, strip_member_ordinals=False)


def extract_subscript_suffix(root: str) -> str:
    match = SUBSCRIPT_SUFFIX_RE.search(root)
    return match.group(1) if match else ""


def append_subscript_suffix_if_missing(root: str, suffix: str) -> str:
    if not root or not suffix:
        return root
    if SUBSCRIPT_SUFFIX_RE.search(root):
        return root
    return root + suffix


def is_mc_or_no_mc_line(line: str) -> bool:
    stripped = line.strip()
    return stripped.startswith(r"\textit{") or stripped.startswith(r"% no MC")


def normalize_transliteration_surface_line(line: str, *, strip_member_ordinals: bool) -> str:
    marker = r"{\large{"
    start = line.find(marker)
    if start == -1:
        return line

    content_start = start + len(marker)
    depth = 1
    index = content_start
    while index < len(line):
        char = line[index]
        if char == "{":
            depth += 1
        elif char == "}":
            depth -= 1
            if depth == 0:
                surface = line[content_start:index]
                normalized_surface = normalize_public_surface_token(
                    surface,
                    strip_member_ordinals=strip_member_ordinals,
                )
                return line[:content_start] + normalized_surface + line[index:]
        index += 1
    return line


def normalize_candidate_surface_lines(
    lines: list[str],
    *,
    strip_member_ordinals: bool,
) -> list[str]:
    normalized_lines: list[str] = []
    for index, line in enumerate(lines):
        stripped = line.strip()
        if index == 0 or not stripped or stripped.startswith("%") or is_mc_or_no_mc_line(stripped):
            normalized_lines.append(line)
            continue
        if r"{\large{" not in stripped:
            normalized_lines.append(line)
            continue
        normalized_lines.append(
            normalize_transliteration_surface_line(
                line,
                strip_member_ordinals=strip_member_ordinals,
            )
        )
    return normalized_lines


def format_entry_heading_footnote(footnote_text: str) -> str:
    return rf"\footnote{{~{footnote_text}}}"


def normalize_root_for_render_policy(root: str) -> str:
    cleaned = resolve_series_roots.sanitize_public_root(root) or ""
    return re.sub(r"[₀₁₂₃₄₅₆₇₈₉]+$", "", cleaned)


def resolve_entry_heading_character(entry: dict[str, Any]) -> str:
    if entry.get("packet_kind") == "missing_series":
        head_character, head_candidate = resolve_missing_series_head(entry)
        resolved = entry.get("resolved_series_root") or {}
        display_head_character = resolved.get("display_head_graph") or head_character
        return render_missing_series_heading_character(display_head_character, head_candidate)
    tex_entry = entry.get("tex_entry") or {}
    head = (tex_entry.get("head") or {}).get("raw")
    if isinstance(head, str) and head.strip():
        return head
    return entry.get("id") or "unknown"


def format_override_note(template: str, **kwargs: str) -> str:
    try:
        return template.format(**kwargs).strip()
    except (KeyError, IndexError, ValueError):
        return template.strip()


def extract_visible_graphs_from_text(text: str) -> list[str]:
    if not text:
        return []
    graphs: list[str] = [match.group(0) for match in BS_VISIBLE_GRAPH_RE.finditer(text)]
    for match in BS_INCLUDEGRAPHICS_RE.finditer(text):
        stem = Path(match.group("path")).stem.strip()
        if not stem:
            continue
        stem_graphs = [graph for graph in BS_VISIBLE_GRAPH_RE.findall(stem)]
        if len(stem_graphs) == 1:
            graphs.append(stem_graphs[0])
        else:
            graphs.append(f"[img:{stem}]")
    return dedupe_preserve(graphs)


def resolve_entry_head_graph(entry: dict[str, Any]) -> str:
    heading = resolve_entry_heading_character(entry)
    graphs = extract_visible_graphs_from_text(heading)
    if graphs:
        return graphs[0]
    return heading.strip() or str(entry.get("id") or "unknown")


def format_gsc_label(gsc_id: str, head_graph: str) -> str:
    """Return a linked GSC series label: 'head_graph~\\gsclink{gsc_id}'.

    Used in Baxter--Sagart notes to identify a series by its head character
    and provide a live PDF hyperlink to the entry.  Both components are
    present so the reader can identify the series visually and click through.
    """
    if head_graph:
        return rf"{head_graph}~\gsclink{{{gsc_id}}}"
    return rf"\gsclink{{{gsc_id}}}"


def source_head_verification_for_gsc_id(merge: dict[str, Any], gsc_id: str) -> dict[str, Any]:
    verification = merge.get("source_head_verification") or {}
    if not isinstance(verification, dict):
        return {}
    record = verification.get(gsc_id)
    return record if isinstance(record, dict) else {}


def format_source_verified_gsc_label(
    gsc_id: str,
    source_head_graph: str | None,
    verified: bool,
) -> str:
    if verified and source_head_graph:
        return rf"{source_head_graph}~\gsclink{{{gsc_id}}}"
    return rf"\gsclink{{{gsc_id}}}"


def format_source_verified_gsc_label_for_merge(merge: dict[str, Any], gsc_id: str) -> str:
    record = source_head_verification_for_gsc_id(merge, gsc_id)
    source_head_graph = str(record.get("schuessler_source_head_graph") or "").strip()
    verified = bool(record.get("schuessler_source_head_verified"))
    return format_source_verified_gsc_label(gsc_id, source_head_graph or None, verified)


def collect_candidate_visible_graph_inventory(candidate: dict[str, Any]) -> set[str]:
    graphs: set[str] = set()
    character = str(candidate.get("character") or "").strip()
    if character:
        graphs.add(character)
    render_latex = candidate.get("render_latex")
    if isinstance(render_latex, str) and render_latex.strip():
        graphs.update(extract_visible_graphs_from_text(render_latex))
    return graphs


def collect_entry_visible_graph_inventory(entry: dict[str, Any]) -> set[str]:
    graphs: set[str] = set()
    graphs.update(extract_visible_graphs_from_text(resolve_entry_heading_character(entry)))
    tex_entry = entry.get("tex_entry") or {}
    raw_block = tex_entry.get("raw_block")
    if isinstance(raw_block, str) and raw_block.strip():
        graphs.update(extract_visible_graphs_from_text(raw_block))
    hierarchy = entry.get("entry_hierarchy") or {}
    for node in hierarchy.get("nodes") or []:
        key_character = node.get("key_character")
        if isinstance(key_character, str) and key_character.strip():
            graphs.add(key_character.strip())
        for field in ("display_line", "rhs_snippet"):
            value = node.get(field)
            if isinstance(value, str) and value.strip():
                graphs.update(extract_visible_graphs_from_text(value))
    for candidate in entry.get("proposed_additions") or []:
        graphs.update(collect_candidate_visible_graph_inventory(candidate))
    return graphs


def sort_graph_inventory(graphs: set[str]) -> list[str]:
    return sorted(graphs)


def compute_secondary_graph_overlap(
    primary_entry: dict[str, Any],
    secondary_entry: dict[str, Any],
) -> dict[str, Any]:
    primary_graphs = collect_entry_visible_graph_inventory(primary_entry)
    secondary_graphs = collect_entry_visible_graph_inventory(secondary_entry)
    duplicate_graphs = primary_graphs & secondary_graphs
    unique_graphs = secondary_graphs - primary_graphs
    return {
        "primary_graphs": primary_graphs,
        "secondary_graphs": secondary_graphs,
        "duplicate_graphs": duplicate_graphs,
        "unique_graphs": unique_graphs,
        "primary_graphs_sorted": sort_graph_inventory(primary_graphs),
        "secondary_graphs_sorted": sort_graph_inventory(secondary_graphs),
        "duplicate_graphs_sorted": sort_graph_inventory(duplicate_graphs),
        "unique_graphs_sorted": sort_graph_inventory(unique_graphs),
    }


def select_secondary_unique_candidates(
    primary_entry: dict[str, Any],
    secondary_entry: dict[str, Any],
) -> tuple[list[dict[str, Any]], list[dict[str, Any]], dict[str, Any]]:
    overlap = compute_secondary_graph_overlap(primary_entry, secondary_entry)
    unique_graphs = overlap["unique_graphs"]
    unique_candidates: list[dict[str, Any]] = []
    duplicate_candidates: list[dict[str, Any]] = []
    for candidate in secondary_entry.get("proposed_additions") or []:
        candidate_graphs = collect_candidate_visible_graph_inventory(candidate)
        if candidate_graphs:
            if candidate_graphs & unique_graphs:
                unique_candidates.append(candidate)
            else:
                duplicate_candidates.append(candidate)
            continue
        character = str(candidate.get("character") or "").strip()
        if character and character in unique_graphs:
            unique_candidates.append(candidate)
        else:
            duplicate_candidates.append(candidate)
    return unique_candidates, duplicate_candidates, overlap


def format_id_list(ids: list[str]) -> str:
    if not ids:
        return ""
    if len(ids) == 1:
        return ids[0]
    if len(ids) == 2:
        return f"{ids[0]} and {ids[1]}"
    return f"{', '.join(ids[:-1])}, and {ids[-1]}"


def build_head_graph_phrase(entries: list[dict[str, Any]]) -> str:
    heads: list[str] = []
    for entry in entries:
        head = resolve_entry_head_graph(entry)
        if head:
            heads.append(head)
    heads = dedupe_preserve(heads)
    if not heads:
        return ""
    if len(heads) == 1 and len(entries) > 1:
        return f", all headed {heads[0]}"
    if len(heads) == 1:
        return f", headed {heads[0]}"
    return f", headed {format_id_list(heads)}"


def compact_source_label_for_key(citation_key: str) -> str:
    return BS_SOURCE_KEY_LABELS.get(citation_key, citation_key)


def extract_compact_source_locators_from_text(text: str) -> list[str]:
    if not text:
        return []
    locators: list[str] = []
    for match in BS_PARENCITE_RE.finditer(text):
        raw_locator = " ".join((match.group("locator") or "").split())
        keys = [key.strip() for key in match.group("keys").split(",") if key.strip()]
        for key in keys:
            label = compact_source_label_for_key(key)
            locators.append(f"{label}: {raw_locator}" if raw_locator else label)
    return dedupe_preserve(locators)


def compact_source_locator_text_for_merge(merge: dict[str, Any]) -> str:
    explicit_locator = str(merge.get("source_locator") or "").strip()
    if explicit_locator:
        return explicit_locator
    primary_id = merge.get("primary_gsc_id") or ""
    secondary_ids = merge.get("secondary_gsc_ids") or []
    first_secondary = secondary_ids[0] if secondary_ids else ""
    formatted_templates: list[str] = []
    for field in ("primary_render_note", "secondary_cross_reference_note", "note"):
        template = str(merge.get(field) or "").strip()
        if not template:
            continue
        formatted_templates.append(
            format_override_note(
                template,
                primary_gsc_id=str(primary_id),
                secondary_gsc_id=str(first_secondary),
            )
        )
    labels_in_order: list[str] = []
    locators_by_label: dict[str, list[str]] = {}
    for text in formatted_templates:
        for match in BS_PARENCITE_RE.finditer(text):
            locator = " ".join((match.group("locator") or "").split())
            keys = [key.strip() for key in match.group("keys").split(",") if key.strip()]
            for key in keys:
                label = compact_source_label_for_key(key)
                if label not in locators_by_label:
                    labels_in_order.append(label)
                    locators_by_label[label] = []
                locators_by_label[label].append(locator)
    rendered_tokens: list[str] = []
    for label in labels_in_order:
        locators = dedupe_preserve([locator for locator in locators_by_label[label] if locator])
        if locators:
            rendered_tokens.extend(f"{label}: {locator}" for locator in locators)
        else:
            rendered_tokens.append(label)
    return "; ".join(rendered_tokens)


def append_source_locator(note_text: str, source_locator: str) -> str:
    note = note_text.strip()
    if not source_locator:
        return note
    if note.endswith("."):
        return f"{note[:-1]} ({source_locator})."
    return f"{note} ({source_locator})."


def build_primary_concluding_note(
    primary_entry: dict[str, Any],
    secondary_entries: list[dict[str, Any]],
    merge: dict[str, Any],
) -> str:
    primary_id = str(merge.get("primary_gsc_id") or primary_entry.get("id") or "")
    secondary_ids = [str(item) for item in (merge.get("secondary_gsc_ids") or []) if str(item)]
    copula = "is" if len(secondary_ids) == 1 else "are"
    cross_reference_label = "a cross-reference" if len(secondary_ids) == 1 else "cross-references"
    primary_label = format_source_verified_gsc_label_for_merge(merge, primary_id)
    secondary_labels = [format_source_verified_gsc_label_for_merge(merge, sid) for sid in secondary_ids]
    secondary_label = secondary_labels[0] if secondary_labels else ""
    secondary_labels_text = format_id_list(secondary_labels) if secondary_labels else ""
    # primary_concluding_note is an explicit curated note with inline citations already embedded.
    # It is returned as-is (no source-locator appended, no head-graph inference).
    template = str(merge.get("primary_concluding_note") or "").strip()
    if template:
        return format_override_note(
            template,
            primary_gsc_id=primary_id,
            secondary_gsc_id=secondary_ids[0] if secondary_ids else "",
            secondary_gsc_ids=", ".join(secondary_ids),
            primary_gsc_link=primary_label,
            secondary_gsc_link=secondary_label,
            secondary_gsc_links=secondary_labels_text,
        ).strip()
    # Generic fallback: use series labels (head char + link); append compact source locator.
    sec_list_text = format_id_list(secondary_labels)
    primary_full = format_id_list([primary_label] + secondary_labels)
    note = (
        f"Schuessler lists {primary_full} separately. "
        f"In the Baxter--Sagart grouping followed here, the material is treated together under {primary_label}. "
        f"Schuessler {sec_list_text} {copula} retained as {cross_reference_label}."
    ).strip()
    return append_source_locator(note, compact_source_locator_text_for_merge(merge))


def build_secondary_compact_cross_reference_note(
    entry: dict[str, Any],
    merge: dict[str, Any],
    primary_entry: dict[str, Any] | None = None,
) -> str:
    secondary_id = str(entry.get("id") or "")
    primary_id = str(merge.get("primary_gsc_id") or "")
    secondary_label = format_source_verified_gsc_label_for_merge(merge, secondary_id)
    primary_label = format_source_verified_gsc_label_for_merge(merge, primary_id)
    per_secondary_relations = merge.get("per_secondary_relations") or {}
    if isinstance(per_secondary_relations, dict):
        relation = per_secondary_relations.get(secondary_id) or {}
        if isinstance(relation, dict):
            template = str(relation.get("secondary_compact_note") or "").strip()
            if template:
                return format_override_note(
                    template,
                    primary_gsc_id=primary_id,
                    secondary_gsc_id=secondary_id,
                    primary_gsc_link=primary_label,
                    secondary_gsc_link=secondary_label,
                ).strip()
    # secondary_compact_note is an explicit curated note with inline citations already embedded.
    # It is returned as-is (no source-locator appended, no head-graph inference).
    template = str(merge.get("secondary_compact_note") or "").strip()
    if template:
        return format_override_note(
            template,
            primary_gsc_id=primary_id,
            secondary_gsc_id=secondary_id,
            primary_gsc_link=primary_label,
            secondary_gsc_link=secondary_label,
        ).strip()
    # Generic fallback: use series labels (head char + link); append compact source locator.
    note = (
        f"Schuessler lists {secondary_label} as a separate series. "
        f"In the Baxter--Sagart grouping followed here, see {primary_label}. "
        "Retained as a Schuessler cross-reference."
    )
    return append_source_locator(note, compact_source_locator_text_for_merge(merge))


def extract_preamble(main_tex_path: Path) -> str:
    source = main_tex_path.read_text(encoding="utf-8")
    marker = "\\begin{document}"
    if marker not in source:
        raise ValueError(f"{main_tex_path} does not contain \\begin{{document}}.")
    preamble = ensure_twoside_documentclass(source.split(marker, 1)[0].rstrip())
    return ensure_biblatex_resource(preamble) + "\n"


def ensure_twoside_documentclass(preamble: str) -> str:
    pattern = re.compile(r"\\documentclass(?:\[(?P<options>[^\]]*)\])?\{(?P<class>[^}]+)\}")

    def replace(match: re.Match[str]) -> str:
        options = [option.strip() for option in (match.group("options") or "").split(",") if option.strip()]
        if any(option == "twoside" or option.startswith("twoside=") for option in options):
            return match.group(0)
        options.insert(0, "twoside")
        option_block = "[" + ", ".join(options) + "]"
        return f"\\documentclass{option_block}{{{match.group('class')}}}"

    return pattern.sub(replace, preamble, count=1)


def ensure_biblatex_resource(preamble: str) -> str:
    addbibresource = r"\addbibresource{asia.bib}"
    if addbibresource in preamble:
        return preamble

    bibliography_pattern = re.compile(r"\\bibliography\{(?P<resource>asia(?:\.bib)?)\}")
    if bibliography_pattern.search(preamble):
        return bibliography_pattern.sub(lambda _: addbibresource, preamble, count=1)

    return preamble.rstrip() + "\n" + addbibresource


def render_markdown_to_latex(source_path: Path) -> str:
    if not source_path.exists():
        raise FileNotFoundError(f"Introduction Markdown file not found: {source_path}")

    filter_path = Path(__file__).with_name("pandoc_unnumbered_headers.lua")
    if not filter_path.exists():
        raise FileNotFoundError(f"Pandoc header filter missing: {filter_path}")

    try:
        completed = subprocess.run(
            [
                "pandoc",
                "-f",
                "markdown+raw_tex",
                "-t",
                "latex",
                "--lua-filter",
                str(filter_path),
                "--wrap=none",
                str(source_path),
            ],
            check=True,
            capture_output=True,
            text=True,
        )
    except FileNotFoundError as exc:
        raise FileNotFoundError("pandoc is required to render the introduction Markdown.") from exc
    except subprocess.CalledProcessError as exc:
        stderr = (exc.stderr or "").strip()
        raise RuntimeError(f"pandoc failed while rendering {source_path}: {stderr}") from exc

    return completed.stdout.rstrip() + "\n"


def read_pdf_page_text(pdf_path: Path, page_number: int) -> str:
    try:
        completed = subprocess.run(
            ["pdftotext", "-f", str(page_number), "-l", str(page_number), str(pdf_path), "-"],
            check=True,
            capture_output=True,
            text=True,
        )
    except (FileNotFoundError, subprocess.CalledProcessError):
        return ""
    return completed.stdout


def extract_source_label_fragment(page_text: str) -> str | None:
    for raw_line in page_text.splitlines():
        line = raw_line.strip()
        if not line:
            continue
        if "*" not in line:
            continue
        if not re.search(r"(?i)\b(?:OCM|oeM|OeM)\b", line) and "rime" not in line and "GSR" not in line:
            continue
        fragments = [
            fragment.rstrip(".,;")
            for fragment in re.findall(r"\*[^,\s;(){}\[\]]+", line)
            if re.fullmatch(r"\*[-A-Za-zəɨɯŋṅʷ()]+", fragment.rstrip(".,;"))
        ]
        if fragments:
            return ", ".join(fragments)
    return None


def extract_section_source_label(entries: list[dict[str, Any]]) -> tuple[str, str, str]:
    pages: list[int] = []
    for entry in entries:
        value = (entry.get("schuessler") or {}).get("source_page_number")
        if value is None:
            continue
        try:
            pages.append(int(value))
        except (TypeError, ValueError):
            continue
    if not pages:
        return RHYME_LABEL_FALLBACK, "unavailable", "source page unavailable"
    page_number = min(pages)
    for pdf_path in RHYME_SECTION_SOURCE_PDFS:
        page_text = read_pdf_page_text(pdf_path, page_number)
        source_label = extract_source_label_fragment(page_text)
        if source_label:
            source_label = re.sub(r"\s+", " ", source_label).strip()
            confidence = "high"
            if any(ch in source_label for ch in ";:~?()[]{}") or "," in source_label or "/" in source_label:
                confidence = "medium"
            if any(ch in source_label for ch in "~;:?") or source_label == RHYME_LABEL_FALLBACK:
                confidence = "low"
            return source_label, confidence, pdf_path.name
    return RHYME_LABEL_FALLBACK, "unavailable", "source label unavailable"


def nathan_rhyme_pattern_from_oc(oc_bs: str | None) -> str | None:
    primary = resolve_series_roots.extract_primary_oc_form(oc_bs)
    if primary is None:
        return None
    stripped = resolve_series_roots.strip_oc_prefixes(primary, mode="broad")
    parts = resolve_series_roots.split_onset_rhyme(stripped)
    if parts is None:
        return None
    _, rhyme = parts
    vowel, coda = resolve_series_roots.normalize_rhyme(rhyme, mode="broad")
    if not vowel and not coda:
        return None
    return f"*{vowel}{coda}"


def dominant_oc_rhyme_patterns(entries: list[dict[str, Any]]) -> tuple[list[tuple[str, int]], int]:
    counts: Counter[str] = Counter()
    for entry in entries:
        for candidate in entry.get("proposed_additions", []):
            candidate_values: list[str] = []
            for row in candidate.get("bs_gsr_rows", []) or []:
                oc_bs = row.get("oc_bs")
                if oc_bs:
                    candidate_values.append(oc_bs)
            if not candidate_values:
                node_root = candidate.get("resolved_node_root") or {}
                if node_root.get("oc_bs"):
                    candidate_values.append(node_root["oc_bs"])
            for oc_bs in dedupe_preserve(candidate_values):
                pattern = nathan_rhyme_pattern_from_oc(oc_bs)
                if pattern:
                    counts[pattern] += 1
    ranked = counts.most_common()
    total = sum(counts.values())
    return ranked, total


def heading_notes_for_section(section: int | None) -> str:
    if section is None:
        return ""
    return RHYME_SECTION_LABEL_NOTES.get(section, "")


def dedupe_preserve(values: list[str]) -> list[str]:
    result: list[str] = []
    seen: set[str] = set()
    for value in values:
        if value not in seen:
            seen.add(value)
            result.append(value)
    return result


def entry_sort_key(entry: dict[str, Any]) -> tuple[int, int, str]:
    schuessler = entry.get("schuessler") or {}
    rhyme_section = schuessler.get("rhyme_section")
    series_number = schuessler.get("series_number")
    if rhyme_section is not None and series_number is not None:
        return (int(rhyme_section), int(series_number), entry["id"])
    left, _, right = entry["id"].partition("-")
    try:
        return (int(left), int(right), entry["id"])
    except ValueError:
        return (9999, 9999, entry["id"])


def sort_entries(entries: list[dict[str, Any]]) -> list[dict[str, Any]]:
    return sorted(entries, key=entry_sort_key)


def build_baxter_sagart_rendering_plan(
    entries: list[dict[str, Any]],
    overrides: dict[str, Any] | None,
) -> dict[str, Any]:
    if not overrides:
        return {"status": "disabled", "description": "No overrides provided.", "merges": [], "skipped_merges": []}

    entry_by_id = {entry["id"]: entry for entry in entries}
    primary_to_merge: dict[str, dict[str, Any]] = {}
    secondary_to_merge: dict[str, dict[str, Any]] = {}
    active_merges: list[dict[str, Any]] = []
    skipped_merges: list[dict[str, Any]] = []

    for raw_merge in overrides.get("merges") or []:
        primary_gsc_id = str(raw_merge.get("primary_gsc_id") or "").strip()
        secondary_ids = [str(item).strip() for item in (raw_merge.get("secondary_gsc_ids") or []) if str(item).strip()]
        status = str(raw_merge.get("status") or "").strip()
        root_policy = str(raw_merge.get("root_policy") or "").strip()
        numbering_policy = str(raw_merge.get("numbering_policy") or "").strip()
        bs_group_id = str(raw_merge.get("bs_group_id") or "").strip()

        if not primary_gsc_id or not secondary_ids:
            skipped_merges.append(
                {
                    "primary_gsc_id": primary_gsc_id or "(missing)",
                    "secondary_gsc_ids": secondary_ids,
                    "reason": "missing-primary-or-secondary",
                    "bs_group_id": bs_group_id,
                }
            )
            continue
        if status not in BS_RENDERING_ALLOWED_STATUSES:
            skipped_merges.append(
                {
                    "primary_gsc_id": primary_gsc_id,
                    "secondary_gsc_ids": secondary_ids,
                    "reason": f"unsupported-status:{status or 'missing'}",
                    "bs_group_id": bs_group_id,
                }
            )
            continue
        if root_policy != "preserve-current-roots" or numbering_policy != "no-renumbering":
            skipped_merges.append(
                {
                    "primary_gsc_id": primary_gsc_id,
                    "secondary_gsc_ids": secondary_ids,
                    "reason": "unsupported-policy",
                    "bs_group_id": bs_group_id,
                }
            )
            continue
        if primary_gsc_id not in entry_by_id or any(secondary_id not in entry_by_id for secondary_id in secondary_ids):
            skipped_merges.append(
                {
                    "primary_gsc_id": primary_gsc_id,
                    "secondary_gsc_ids": secondary_ids,
                    "reason": "entry-not-in-active-render-set",
                    "bs_group_id": bs_group_id,
                }
            )
            continue
        if primary_gsc_id in secondary_ids:
            skipped_merges.append(
                {
                    "primary_gsc_id": primary_gsc_id,
                    "secondary_gsc_ids": secondary_ids,
                    "reason": "self-reference",
                    "bs_group_id": bs_group_id,
                }
            )
            continue
        if primary_gsc_id in secondary_to_merge or primary_gsc_id in primary_to_merge:
            skipped_merges.append(
                {
                    "primary_gsc_id": primary_gsc_id,
                    "secondary_gsc_ids": secondary_ids,
                    "reason": "duplicate-primary",
                    "bs_group_id": bs_group_id,
                }
            )
            continue
        if any(secondary_id in secondary_to_merge or secondary_id in primary_to_merge for secondary_id in secondary_ids):
            skipped_merges.append(
                {
                    "primary_gsc_id": primary_gsc_id,
                    "secondary_gsc_ids": secondary_ids,
                    "reason": "secondary-conflict",
                    "bs_group_id": bs_group_id,
                }
            )
            continue

        primary_entry = entry_by_id[primary_gsc_id]
        primary_root = normalize_root_for_render_policy(entry_display_root(primary_entry))
        roots_changed = any(
            normalize_root_for_render_policy(entry_display_root(entry_by_id[secondary_id]))
            and normalize_root_for_render_policy(entry_display_root(entry_by_id[secondary_id])) != primary_root
            for secondary_id in secondary_ids
        )
        if roots_changed:
            skipped_merges.append(
                {
                    "primary_gsc_id": primary_gsc_id,
                    "secondary_gsc_ids": secondary_ids,
                    "reason": "root-change-required",
                    "bs_group_id": bs_group_id,
                }
            )
            continue

        merge = {
            "primary_gsc_id": primary_gsc_id,
            "secondary_gsc_ids": secondary_ids,
            "bs_group_id": bs_group_id,
            "status": status,
            "root_policy": root_policy,
            "numbering_policy": numbering_policy,
            "note": str(raw_merge.get("note") or "").strip(),
            "primary_render_note": str(raw_merge.get("primary_render_note") or "").strip(),
            "secondary_cross_reference_note": str(raw_merge.get("secondary_cross_reference_note") or "").strip(),
            "primary_concluding_note": str(raw_merge.get("primary_concluding_note") or "").strip(),
            "secondary_compact_note": str(raw_merge.get("secondary_compact_note") or "").strip(),
            "source_head_verification": raw_merge.get("source_head_verification") or {},
            "per_secondary_relations": raw_merge.get("per_secondary_relations") or {},
            "roots_changed": False,
            "numbering_changed": False,
        }
        active_merges.append(merge)
        primary_to_merge[primary_gsc_id] = merge
        for secondary_id in secondary_ids:
            secondary_to_merge[secondary_id] = merge

    return {
        "status": overrides.get("status") or "configured",
        "description": overrides.get("description") or "",
        "merges": active_merges,
        "skipped_merges": skipped_merges,
        "primary_to_merge": primary_to_merge,
        "secondary_to_merge": secondary_to_merge,
    }


def entry_rhyme_section(entry: dict[str, Any]) -> int | None:
    schuessler = entry.get("schuessler") or {}
    value = schuessler.get("rhyme_section")
    if value is None:
        coverage = entry.get("coverage") or {}
        value = coverage.get("rhyme_section")
    if value is None:
        left, _, _ = entry["id"].partition("-")
        value = left
    try:
        return int(value)
    except (TypeError, ValueError):
        return None


def group_entries_by_rhyme_section(
    entries: list[dict[str, Any]],
) -> list[tuple[int | None, list[dict[str, Any]]]]:
    groups: list[tuple[int | None, list[dict[str, Any]]]] = []
    for entry in sort_entries(entries):
        key = entry_rhyme_section(entry)
        if groups and groups[-1][0] == key:
            groups[-1][1].append(entry)
            continue
        groups.append((key, [entry]))
    return groups


def section_subsection_hints_by_section(entries: list[dict[str, Any]]) -> dict[int, str]:
    counts_by_section: dict[int, dict[str, int]] = {}
    for entry in entries:
        section = entry_rhyme_section(entry)
        if section is None:
            continue
        subsection = (entry.get("tex_entry") or {}).get("subsection")
        if not isinstance(subsection, str):
            continue
        normalized = subsection.strip()
        if not normalized:
            continue
        section_counts = counts_by_section.setdefault(section, {})
        section_counts[normalized] = section_counts.get(normalized, 0) + 1
    return {
        section: sorted(counts.items(), key=lambda item: (-item[1], item[0]))[0][0]
        for section, counts in counts_by_section.items()
        if counts
    }


def section_subsection_hint(entries: list[dict[str, Any]]) -> str | None:
    counts: dict[str, int] = {}
    for entry in entries:
        tex_entry = entry.get("tex_entry") or {}
        subsection = tex_entry.get("subsection")
        if not isinstance(subsection, str):
            continue
        normalized = subsection.strip()
        if not normalized:
            continue
        counts[normalized] = counts.get(normalized, 0) + 1
    if not counts:
        return None
    return sorted(counts.items(), key=lambda item: (-item[1], item[0]))[0][0]


def resolve_rhyme_label(
    section: int | None,
    *,
    subsection_hints: dict[int, str],
) -> tuple[str, str]:
    if section is None:
        return RHYME_LABEL_FALLBACK, "fallback_unavailable"
    subsection_hint = subsection_hints.get(section)
    if subsection_hint:
        return subsection_hint, "tex_subsection"
    schuessler_hint = SCHUESSLER_RHYME_LABEL_HINTS.get(section)
    if schuessler_hint:
        return schuessler_hint, "schuessler_heading_hint"
    return RHYME_LABEL_FALLBACK, "fallback_unavailable"


def resolve_final_rhyme_label(section: int | None) -> str:
    if section is None:
        return RHYME_LABEL_FALLBACK
    return RHYME_SECTION_FINAL_LABELS.get(section, RHYME_LABEL_FALLBACK)


def format_legacy_rhyme_section_heading(
    section: int | None,
    entries: list[dict[str, Any]],
    *,
    subsection_hints: dict[int, str] | None = None,
) -> str:
    section_label = "Unnumbered" if section is None else f"{section:02d}"
    if subsection_hints is None:
        subsection_hints = section_subsection_hints_by_section(entries)
    rhyme_label, _ = resolve_rhyme_label(section, subsection_hints=subsection_hints)
    return f"{section_label}. {rhyme_label}"


def format_rhyme_section_heading(
    section: int | None,
    entries: list[dict[str, Any]],
    *,
    subsection_hints: dict[int, str] | None = None,
) -> str:
    section_label = "Unnumbered" if section is None else f"{section:02d}"
    rhyme_label = resolve_final_rhyme_label(section)
    return f"{section_label}. {rhyme_label}"


def render_right_hand_page_break() -> list[str]:
    return [
        r"\clearpage",
        r"\ifodd\value{page}\else",
        r"  \thispagestyle{empty}",
        r"  \null",
        r"  \clearpage",
        r"\fi",
        "",
    ]


def render_centered_section_heading(title: str, *, mark_text: str | None = None) -> list[str]:
    return [
        r"\begin{center}",
        rf"{{\Large\bfseries {title}\par}}",
        r"\end{center}",
        rf"\markright{{{mark_text or title}}}",
        "",
    ]


def render_running_header_setup() -> list[str]:
    return [
        r"\clearpairofpagestyles",
        rf"\lehead{{\small {BOOK_SHORT_TITLE}}}",
        r"\lohead{}",
        r"\rehead{}",
        rf"\rohead{{\small \rightmark}}",
        r"\cfoot{\pagemark}",
        r"\pagestyle{scrheadings}",
        "",
    ]


def render_title_page() -> list[str]:
    return [
        r"\begin{titlepage}",
        r"\thispagestyle{empty}",
        r"\centering",
        r"\vspace*{0.16\textheight}",
        rf"{{\Huge\bfseries {BOOK_TITLE}\par}}",
        r"\vspace{1.4em}",
        rf"{{\Large {BOOK_SUBTITLE}\par}}",
        r"\vfill",
        rf"{{\Large {BOOK_AUTHOR}\par}}",
        rf"{{\large {BOOK_FRONTMATTER_VERSION}\par}}",
        r"\end{titlepage}",
        "",
    ]


def render_introduction(
    introduction_source: Path,
    introduction_output: Path,
) -> list[str]:
    latex = render_markdown_to_latex(introduction_source)
    write_output(introduction_output, latex)
    return [
        *render_right_hand_page_break(),
        r"\markright{Introduction}",
        *latex.splitlines(),
        "",
    ]


def render_bibliography() -> list[str]:
    return [
        *render_right_hand_page_break(),
        r"\markright{Bibliography}",
        r"\begin{center}",
        r"{\Large\bfseries Bibliography\par}",
        r"\end{center}",
        r"\printbibliography[heading=none]",
        "",
    ]


def render_semantic_section(semantic_data: dict[str, Any]) -> list[str]:
    items = semantic_data.get("items") or []
    if not items:
        return []
    lines = [
        r"\begin{multicols*}{2}",
        r"\raggedcolumns",
        r"\begin{spacing}{0.8}",
        r"\begin{itemize}[noitemsep]",
    ]
    for item in items:
        graph = item.get("graph_raw") or "—"
        abbreviation = item.get("abbreviation") or ""
        expanded = item.get("expanded_latin") or ""
        notes = item.get("notes") or ""
        # Keep the Unicode graph in the source data; use the existing glyph
        # image when the book's configured fonts cannot render this character.
        body = {"𣒚": r"\includegraphics[width=4mm]{U+2349A.png}"}.get(graph, graph)
        if abbreviation:
            body += rf" \textbf{{{abbreviation}}}"
        if expanded and expanded != abbreviation:
            body += f" {expanded}"
        if notes:
            body += f" --- {notes}"
        lines.append(r"\item " + body)
    lines.extend(
        [
            r"\end{itemize}",
            r"\end{spacing}",
            r"\end{multicols*}",
            "",
        ]
    )
    return lines


def build_existing_heading_line(entry: dict[str, Any]) -> str:
    tex_entry = entry["tex_entry"]
    return (
        f"\\paragraph{{\\textoversetlarge{{{entry['id']}}}{{{tex_entry['head']['raw']}}}}}"
        f"{tex_entry['head'].get('heading_extra_raw', '')}"
    )


def collect_candidate_pinyins(candidate: dict[str, Any]) -> list[str]:
    return dedupe_preserve(
        [row["pinyin"] for row in candidate["mand2mc_rows"] if row.get("pinyin")]
        + [row["pinyin"] for row in candidate["bs_gsr_rows"] if row.get("pinyin")]
    )


def collect_candidate_mc_forms(candidate: dict[str, Any]) -> list[str]:
    resolution = candidate.get("mc_resolution") or mc_resolution.resolve_candidate_mc(candidate)
    return resolution["display_forms"]


def collect_candidate_gsr_values(candidate: dict[str, Any]) -> list[str]:
    return dedupe_preserve(
        [row["gsr"] for row in candidate["mand2mc_rows"] if row.get("gsr")]
        + [row["gsr"] for row in candidate["bs_gsr_rows"] if row.get("gsr")]
    )


def apply_reading_glosses(lines: list[str], candidate: dict[str, Any]) -> list[str]:
    """Attach approved lexical glosses to the specified rendered reading only."""
    grouped: dict[str, list[str]] = {}
    for item in candidate.get("reading_glosses", []):
        if item.get("status") == "approved":
            grouped.setdefault(item["reading"], []).append(item["english"])
    result = list(lines)
    for reading, glosses in grouped.items():
        marker = rf"\textit{{{reading}}};"
        hits = sum(line.count(marker) for line in result)
        if hits != 1:
            raise ValueError(f"Expected exactly one rendered reading {reading!r} for {candidate.get('character')!r}; found {hits}")
        replacement = rf"\textit{{{reading}}} ‘{'; '.join(glosses)}’;"
        result = [line.replace(marker, replacement) for line in result]
    return result


def render_added_readings(lines: list[str], candidate: dict[str, Any]) -> list[str]:
    """Render scoped reading additions even when a candidate preserves source TeX."""
    result = list(lines)
    for reading in candidate.get("approved_added_readings", []):
        marker = rf"\textit{{{reading}}};"
        if sum(line.count(marker) for line in result):
            continue
        indexes = [i for i, line in enumerate(result) if r"\textit{" in line]
        if not indexes:
            raise ValueError(f"Cannot place added reading for {candidate.get('character')!r}: no existing reading")
        result.insert(indexes[-1] + 1, marker)
    return result


def render_candidate_lines(
    candidate: dict[str, Any],
    *,
    strip_member_ordinals: bool = False,
) -> list[str]:
    render_latex = candidate.get("render_latex")
    if render_latex:
        lines = [
            line.rstrip()
            for line in render_latex.splitlines()
            if line.strip() and "[MC disagreement among imported sources]" not in line
        ]
        return apply_reading_glosses(render_added_readings(normalize_candidate_surface_lines(
            lines,
            strip_member_ordinals=strip_member_ordinals,
        ), candidate), candidate)

    character = candidate["character"]
    pinyins = collect_candidate_pinyins(candidate)
    mc_forms = collect_candidate_mc_forms(candidate)
    gsr_values = collect_candidate_gsr_values(candidate)
    transliteration_latex = candidate.get("transliteration_latex")

    first_line = character
    if pinyins:
        first_line += f"\t%{' / '.join(pinyins)}"
    lines = [first_line]

    if transliteration_latex:
        lines.extend(line.rstrip() for line in transliteration_latex.splitlines() if line.strip())

    if mc_forms:
        for index, mc_form in enumerate(mc_forms):
            comment = ""
            if index == 0 and gsr_values:
                comment = "\t%" + ", ".join(gsr_values)
            lines.append(f"\\textit{{{mc_form}}};{comment}")
    elif gsr_values:
        lines.append("% no MC extracted\t%" + ", ".join(gsr_values))

    return apply_reading_glosses(normalize_candidate_surface_lines(
        lines,
        strip_member_ordinals=strip_member_ordinals,
    ), candidate)


def resolve_candidate_display_character(candidate: dict[str, Any]) -> str:
    character = candidate["character"]
    render_latex = candidate.get("render_latex")
    if render_latex:
        first_line = render_latex.splitlines()[0].strip()
        if first_line.startswith(character):
            if "\t%" in first_line:
                return first_line.split("\t%", 1)[0]
            return first_line
    return character


def render_candidate_body_lines(
    candidate: dict[str, Any],
    *,
    strip_member_ordinals: bool = False,
) -> list[str]:
    lines = render_candidate_lines(
        candidate,
        strip_member_ordinals=strip_member_ordinals,
    )
    return lines[1:] if len(lines) > 1 else []


def build_candidate_heading_line(candidate: dict[str, Any]) -> str:
    line = rf"{{\Large{{{resolve_candidate_display_character(candidate)}}}}}"
    pinyins = collect_candidate_pinyins(candidate)
    if pinyins:
        line += f"\t%{' / '.join(pinyins)}"
    return line


def render_candidate_node(
    candidate: dict[str, Any],
    candidate_children: dict[str, list[dict[str, Any]]],
) -> list[str]:
    lines = [r"\item " + build_candidate_heading_line(candidate)]
    body_lines = render_candidate_body_lines(candidate)
    transliteration_lines: list[str] = []
    mc_lines: list[str] = []
    for line in body_lines:
        if line.startswith(r"\textit{") or line.startswith("% no MC"):
            mc_lines.append(line)
        else:
            transliteration_lines.append(line)
    lines.extend(transliteration_lines)
    root_data = candidate.get("resolved_node_root") or {}
    resolved_node_root = root_data.get("display_root") or root_data.get("root")
    if resolved_node_root:
        resolved_node_root = normalize_public_root_surface(resolved_node_root)
        # A plain transcription already states this value.  Keep the equation
        # when the transcription contains a semantic component or differs in
        # any other respect: those equations carry additional information.
        plain_value = rf"{{\large{{{resolved_node_root}}}}},"
        if plain_value not in transliteration_lines:
            lines.append(rf"= {{\large{{{resolved_node_root}}}}},")
    lines.extend(mc_lines)
    children = candidate_children.get(candidate["character"], [])
    if children:
        lines.extend(render_candidate_group_lines(children, candidate_children))
    return lines


def render_candidate_group_lines(
    candidates: list[dict[str, Any]],
    candidate_children: dict[str, list[dict[str, Any]]],
) -> list[str]:
    lines: list[str] = []
    parent_candidates: list[dict[str, Any]] = []
    for candidate in candidates:
        if candidate_children.get(candidate["character"]):
            parent_candidates.append(candidate)
            continue
        lines.extend(
            render_candidate_lines(
                candidate,
                strip_member_ordinals=True,
            )
        )

    if parent_candidates:
        lines.append(r"\begin{itemize}[noitemsep]")
        for candidate in parent_candidates:
            lines.extend(render_candidate_node(candidate, candidate_children))
        lines.append(r"\end{itemize}")
    return lines


def render_head_mc_lines(candidate: dict[str, Any]) -> list[str]:
    mc_forms = collect_candidate_mc_forms(candidate)
    gsr_values = collect_candidate_gsr_values(candidate)
    lines: list[str] = []
    for index, mc_form in enumerate(mc_forms):
        comment = ""
        if index == 0 and gsr_values:
            comment = "\t%" + ", ".join(gsr_values)
        glosses = [item['english'] for item in candidate.get('reading_glosses', [])
                   if item.get('status') == 'approved' and item.get('reading') == mc_form]
        gloss = f" ‘{'; '.join(glosses)}’" if glosses else ""
        lines.append(f"\\textit{{{mc_form}}}{gloss};{comment}")
    return lines


def sanitize_inherited_entry(raw_block: str) -> str:
    lines = []
    for line in raw_block.splitlines():
        stripped = line.strip()
        if not stripped or stripped in {r"\begin{document}", r"\end{document}"}:
            continue
        if not stripped.startswith(COLUMN_CONTEXT_PREFIXES):
            lines.append(line.rstrip())
    return "\n".join(lines)


def revise_inherited_readings(raw_block: str, decisions: list[dict[str, Any]]) -> str:
    for decision in decisions:
        before, after = decision['before'], decision['after']
        anchor = re.compile(r'^' + re.escape(before) + r'$', re.MULTILINE)
        if not before or len(anchor.findall(raw_block)) != 1:
            raise ValueError(f"Inherited reading decision has a changed or ambiguous anchor: {decision['id']}")
        raw_block = anchor.sub(lambda _: after, raw_block, count=1)
    return raw_block


def wrap_entry_guardrail(rendered_entry: str) -> str:
    body = rendered_entry.rstrip()
    return "\n".join(
        [
            r"\pilotentry{%",
            body,
            r"}",
        ]
    )


def resolve_missing_series_head(entry: dict[str, Any]) -> tuple[str, dict[str, Any] | None]:
    resolved = entry.get("resolved_series_root") or {}
    proposed_additions = entry.get("proposed_additions", [])
    head_character = resolved.get("character")
    if resolved.get("source") == "head_graph_supplement" and head_character:
        return head_character, None
    if proposed_additions:
        return proposed_additions[0]["character"], proposed_additions[0]
    candidate_map = {candidate["character"]: candidate for candidate in proposed_additions}
    if head_character:
        return head_character, candidate_map.get(head_character)
    return entry["id"], None


def render_missing_series_heading_character(
    head_character: str,
    head_candidate: dict[str, Any] | None,
) -> str:
    if head_candidate and head_candidate.get("render_latex"):
        first_line = head_candidate["render_latex"].splitlines()[0].strip()
        if first_line.startswith(head_character):
            if "\t%" in first_line:
                return first_line.split("\t%", 1)[0]
            return first_line
    return head_character


def render_missing_series_entry(entry: dict[str, Any]) -> str:
    head_character, head_candidate = resolve_missing_series_head(entry)
    resolved_root_data = entry.get("resolved_series_root") or {}
    display_head_character = resolved_root_data.get("display_head_graph") or head_character
    heading_character = render_missing_series_heading_character(display_head_character, head_candidate)
    entry_root = entry_display_root(entry)
    candidate_root = ""
    if head_candidate is not None:
        candidate_root_data = head_candidate.get("resolved_node_root") or {}
        candidate_root = normalize_public_root_surface(
            candidate_root_data.get("display_root")
            or candidate_root_data.get("root")
            or ""
        )
    if candidate_root:
        resolved_root = append_subscript_suffix_if_missing(
            candidate_root,
            extract_subscript_suffix(entry_root),
        )
    else:
        resolved_root = entry_root
    body_lines = [
        rf"\gsctarget{{{entry['id']}}}",
        f"\\paragraph{{\\textoversetlarge{{{entry['id']}}}{{\\huge{{{heading_character}}}}}}}",
    ]
    if resolved_root:
        root_line = rf"{{\large{{{resolved_root}}}}},"
        entry_note = (entry.get("published_series_note") or {}).get("text") or ENTRY_HEADING_FOOTNOTE_OVERRIDES.get(entry["id"])
        if entry_note:
            root_line += format_entry_heading_footnote(entry_note)
        body_lines.append(root_line)
    if head_candidate is not None:
        body_lines.extend(render_head_mc_lines(head_candidate))

    candidate_children = hierarchy_utils.collect_candidate_children(entry)
    direct_candidates: list[dict[str, Any]] = []
    head_child_candidates: list[dict[str, Any]] = []
    head_candidate_character = head_candidate["character"] if head_candidate is not None else None
    for candidate in entry["proposed_additions"]:
        if head_candidate_character and candidate["character"] == head_candidate_character:
            continue
        assignment = candidate.get("hierarchy_assignment") or {}
        status = assignment.get("status")
        parent_character = assignment.get("parent_character")
        if status == "assigned-to-inherited-node":
            continue
        if status == "assigned-to-top-level":
            if candidate_children.get(candidate["character"]):
                head_child_candidates.append(candidate)
            else:
                direct_candidates.append(candidate)
            continue
        if status == "assigned-to-candidate-node":
            if head_character and parent_character == head_character:
                if candidate_children.get(candidate["character"]):
                    head_child_candidates.append(candidate)
                else:
                    direct_candidates.append(candidate)
            continue
        direct_candidates.append(candidate)

    body_lines.extend(render_candidate_group_lines(direct_candidates, candidate_children))
    if head_child_candidates:
        body_lines.append(r"\begin{itemize}[noitemsep]")
        for candidate in head_child_candidates:
            body_lines.extend(render_candidate_node(candidate, candidate_children))
        body_lines.append(r"\end{itemize}")
    return "\n".join(body_lines)


def render_existing_addendum_entry(entry: dict[str, Any]) -> str:
    tex_entry = entry["tex_entry"]
    body_lines = [
        f"% Proposed additions from imported sources for {entry['id']}",
    ]
    hierarchy = entry.get("entry_hierarchy") or {}
    hierarchy_nodes = hierarchy.get("nodes") or []
    candidate_children = hierarchy_utils.collect_candidate_children(entry)
    grouped_by_parent: dict[str, list[dict[str, Any]]] = {}
    top_level_candidates = [
        candidate
        for candidate in entry["proposed_additions"]
        if (candidate.get("hierarchy_assignment") or {}).get("status")
        not in {"assigned-to-inherited-node", "assigned-to-candidate-node"}
    ]

    for candidate in entry["proposed_additions"]:
        assignment = candidate.get("hierarchy_assignment") or {}
        if assignment.get("status") == "assigned-to-inherited-node" and assignment.get("parent_character"):
            grouped_by_parent.setdefault(assignment["parent_character"], []).append(candidate)

    body_lines.extend(render_candidate_group_lines(top_level_candidates, candidate_children))
    if grouped_by_parent:
        body_lines.append(r"\begin{itemize}[noitemsep]")
        for node in hierarchy_nodes:
            parent = node.get("key_character")
            grouped_candidates = grouped_by_parent.get(parent) or []
            if not grouped_candidates:
                continue
            if node.get("rhs_snippet"):
                body_lines.append(rf"\item {node['display_line']} = {node['rhs_snippet']}")
            else:
                body_lines.append(rf"\item {node['display_line']}")
            body_lines.extend(render_candidate_group_lines(grouped_candidates, candidate_children))
        body_lines.append(r"\end{itemize}")
    return "\n".join(body_lines)


def render_curated_entry_baseline(entry: dict[str, Any]) -> str:
    if entry["packet_kind"] == "missing_series":
        rendered = render_missing_series_entry(entry)
    else:
        wrapped_tex_entry = sanitize_inherited_entry(entry["tex_entry"]["raw_block"])
        decisions = [d for d in entry.get('inherited_reading_decisions', []) if d.get('status') == 'approved']
        wrapped_tex_entry = revise_inherited_readings(wrapped_tex_entry, decisions)
        addition_block = render_existing_addendum_entry(entry).rstrip()
        rendered = rf"\gsctarget{{{entry['id']}}}" + "\n" + wrapped_tex_entry + "\n\n" + addition_block
    commentary = entry.get("published_series_commentary") or {}
    if commentary.get("status") == "published" and commentary.get("text"):
        rendered += "\n\\par " + commentary["text"]
    return rendered


def render_baxter_sagart_secondary_cross_reference_entry(
    entry: dict[str, Any],
    merge: dict[str, Any],
    primary_entry: dict[str, Any] | None = None,
) -> str:
    entry_id = entry["id"]
    heading_line = rf"\gsctarget{{{entry_id}}}\paragraph{{\textbf{{{entry_id}.}}}}"
    note_text = build_secondary_compact_cross_reference_note(entry, merge, primary_entry=primary_entry)
    return "\n".join([heading_line, note_text])


def render_baxter_sagart_secondary_series_under_primary(
    primary_entry: dict[str, Any],
    secondary_entry: dict[str, Any],
    secondary_gsc_id: str,
) -> dict[str, Any]:
    unique_candidates, duplicate_candidates, overlap = select_secondary_unique_candidates(
        primary_entry,
        secondary_entry,
    )
    if not unique_candidates:
        return {
            "rendered": False,
            "lines": [],
            "unique_candidates": unique_candidates,
            "duplicate_candidates": duplicate_candidates,
            "overlap": overlap,
        }
    heading_graph = resolve_entry_head_graph(secondary_entry)
    lines = [
        rf"\item \textbf{{Schuessler {secondary_gsc_id}}} ({heading_graph})",
    ]
    for candidate in unique_candidates:
        lines.extend(
            render_candidate_lines(
                candidate,
                strip_member_ordinals=True,
            )
        )
    return {
        "rendered": True,
        "lines": lines,
        "unique_candidates": unique_candidates,
        "duplicate_candidates": duplicate_candidates,
        "overlap": overlap,
    }


def render_baxter_sagart_primary_grouping_block(
    primary_entry: dict[str, Any],
    merge: dict[str, Any],
    entry_by_id: dict[str, dict[str, Any]],
) -> str:
    secondary_ids = merge.get("secondary_gsc_ids") or []
    if not secondary_ids:
        return ""
    secondary_entries = [
        entry_by_id[secondary_id]
        for secondary_id in secondary_ids
        if secondary_id in entry_by_id
    ]
    lines = [r"\medskip"]
    secondary_material_lines: list[str] = []
    for secondary_id in secondary_ids:
        secondary_entry = entry_by_id.get(secondary_id)
        if not secondary_entry:
            continue
        rendered_secondary = render_baxter_sagart_secondary_series_under_primary(
            primary_entry,
            secondary_entry,
            secondary_id,
        )
        if rendered_secondary["rendered"]:
            secondary_material_lines.extend(rendered_secondary["lines"])
    if secondary_material_lines:
        lines.append(r"\begin{itemize}[noitemsep]")
        lines.extend(secondary_material_lines)
        lines.append(r"\end{itemize}")
    concluding_note = build_primary_concluding_note(primary_entry, secondary_entries, merge)
    lines.append(rf"\baxtersagartnote{{{concluding_note}}}")
    return "\n".join(lines)


def render_curated_entry(
    entry: dict[str, Any],
    *,
    bs_rendering_plan: dict[str, Any] | None = None,
    entry_by_id: dict[str, dict[str, Any]] | None = None,
) -> str:
    entry_id = entry["id"]
    plan = bs_rendering_plan or {}
    secondary_to_merge = plan.get("secondary_to_merge") or {}
    primary_to_merge = plan.get("primary_to_merge") or {}

    if entry_id in secondary_to_merge:
        return render_baxter_sagart_secondary_cross_reference_entry(entry, secondary_to_merge[entry_id])

    rendered = render_curated_entry_baseline(entry)
    if entry_id in primary_to_merge and entry_by_id is not None:
        grouping_block = render_baxter_sagart_primary_grouping_block(entry, primary_to_merge[entry_id], entry_by_id)
        if grouping_block.strip():
            rendered = rendered.rstrip() + "\n\n" + grouping_block
    return rendered


def render_entry_blocks(
    entries: list[dict[str, Any]],
    *,
    bs_rendering_plan: dict[str, Any] | None = None,
    entry_by_id: dict[str, dict[str, Any]] | None = None,
) -> list[str]:
    resolved_entry_map = entry_by_id or {entry["id"]: entry for entry in entries}
    plan = bs_rendering_plan or {}
    secondary_to_merge = plan.get("secondary_to_merge") or {}
    primary_to_merge = plan.get("primary_to_merge") or {}
    lines: list[str] = []
    for entry in entries:
        entry_id = entry["id"]
        if entry_id in secondary_to_merge:
            merge = secondary_to_merge[entry_id]
            primary_gsc_id = merge.get("primary_gsc_id") or ""
            primary_entry = resolved_entry_map.get(primary_gsc_id)
            lines.append(
                wrap_entry_guardrail(
                    render_baxter_sagart_secondary_cross_reference_entry(
                        entry, merge, primary_entry=primary_entry
                    )
                )
            )
            lines.append("")
            continue

        lines.append(wrap_entry_guardrail(render_curated_entry_baseline(entry)))
        lines.append("")
        if entry_id in primary_to_merge:
            grouping_block = render_baxter_sagart_primary_grouping_block(
                entry,
                primary_to_merge[entry_id],
                resolved_entry_map,
            )
            if grouping_block.strip():
                lines.append(grouping_block)
                lines.append("")
    return lines


def render_document(
    entries: list[dict[str, Any]],
    main_tex_path: Path,
    semantic_data: dict[str, Any] | None = None,
    introduction_source_path: Path = Path(DEFAULT_INTRODUCTION_SOURCE),
    introduction_output_path: Path = Path(DEFAULT_INTRODUCTION_OUTPUT),
    bs_rendering_overrides: dict[str, Any] | None = None,
) -> str:
    bs_rendering_plan = build_baxter_sagart_rendering_plan(entries, bs_rendering_overrides)
    entry_by_id = {entry["id"]: entry for entry in entries}
    rhyme_groups = group_entries_by_rhyme_section(entries)
    body = [
        "\\begin{document}",
        "% GENERATED FILE - DO NOT EDIT BY HAND.",
    ]
    body.extend(COLUMN_GUARDRAIL_MACROS)
    body.append("")
    body.extend(render_running_header_setup())
    body.extend(render_title_page())
    body.extend(render_introduction(introduction_source_path, introduction_output_path))
    if semantic_data:
        body.extend(
            render_centered_section_heading(
                SEMANTIC_COMPONENTS_TITLE,
                mark_text=SEMANTIC_COMPONENTS_TITLE,
            )
        )
        body.extend(render_semantic_section(semantic_data))
    body.extend(
        render_centered_section_heading(
            DICTIONARY_SECTION_TITLE,
            mark_text=DICTIONARY_SECTION_TITLE,
        )
    )
    for section, group_entries in rhyme_groups:
        heading_text = format_rhyme_section_heading(section, group_entries)
        body.extend(render_right_hand_page_break())
        body.extend(render_centered_section_heading(heading_text, mark_text=heading_text))
        body.extend(
            [
                r"\begin{multicols*}{2}",
                r"\raggedcolumns",
                r"\begin{spacing}{0.7}",
            ]
        )
        body.extend(
            render_entry_blocks(
                group_entries,
                bs_rendering_plan=bs_rendering_plan,
                entry_by_id=entry_by_id,
            )
        )
        body.extend(
            [
                r"\end{spacing}",
                r"\end{multicols*}",
                "",
            ]
        )
    body.extend(render_bibliography())
    body.append("\\end{document}")
    return extract_preamble(main_tex_path) + "\n".join(body) + "\n"


def render_report(
    entries: list[dict[str, Any]],
    tex_path: Path,
    *,
    bs_rendering_plan: dict[str, Any] | None = None,
) -> str:
    entries = sort_entries(entries)
    rhyme_groups = group_entries_by_rhyme_section(entries)
    subsection_hints = section_subsection_hints_by_section(entries)
    plan = bs_rendering_plan or {"merges": [], "skipped_merges": []}
    hinted_sections = sorted(subsection_hints)
    hinted_sections_text = ", ".join(f"{section:02d}" for section in hinted_sections) if hinted_sections else "none"
    lines = [
        "# Generated curated series sample",
        "",
        f"- Generated TeX file: `{tex_path}`",
        "- This file is a review document, not final dictionary output.",
        f"- The introduction is rendered from `{DEFAULT_INTRODUCTION_SOURCE}` via pandoc and cached to `{DEFAULT_INTRODUCTION_OUTPUT}`.",
        "- The bibliography is printed with biblatex at the end of the book.",
        "- Missing-series packets are rendered as provisional dictionary-style draft entries with a resolved packet root line when available.",
        "- Existing-series packets show the original TeX baseline followed by a comparable-format additions block.",
        "- Entries are grouped by Schuessler rhyme section in render order.",
        f"- Baxter-Sagart rendering overrides applied: {len(plan.get('merges') or [])}.",
        f"- Baxter-Sagart rendering overrides skipped: {len(plan.get('skipped_merges') or [])}.",
        f"- Sections with direct `tex_entry.subsection` hints in the active dataset: {hinted_sections_text}.",
        "- Rhyme heading labels now use the curated Nathan-style section labels; see `reports/rhyme_section_headings.md` for the source-vs-evidence comparison.",
        f"- If a section lacks a curated label, headings use `{RHYME_LABEL_FALLBACK}`.",
        r"- Every rhyme section starts with `\clearpage` plus an odd-page check so section headings open on right-hand pages.",
        "",
        "| Rhyme section | Final heading | Entries | Legacy label | Label source |",
        "| --- | --- | ---: | --- | --- |",
    ]
    for section, group_entries in rhyme_groups:
        section_label = "unnumbered" if section is None else f"{section:02d}"
        heading = format_rhyme_section_heading(section, group_entries)
        rhyme_label, source = resolve_rhyme_label(section, subsection_hints=subsection_hints)
        lines.append(
            f"| `{section_label}` | `{heading}` | {len(group_entries)} | `{rhyme_label}` | `{source}` |"
        )
    lines.extend(
        [
        "",
        "| GSC | Packet kind | Existing TeX baseline | Proposed additions | Hierarchy-linked additions |",
        "| --- | --- | --- | ---: | ---: |",
        ]
    )
    for entry in entries:
        hierarchy_linked = sum(
            1
            for candidate in entry.get("proposed_additions", [])
            if (candidate.get("hierarchy_assignment") or {}).get("status")
            in {"assigned-to-inherited-node", "assigned-to-candidate-node"}
        )
        lines.append(
            f"| `{entry['id']}` | `{entry['packet_kind']}` | "
            f"{'yes' if entry.get('tex_entry') else 'no'} | {len(entry['proposed_additions'])} | {hierarchy_linked} |"
        )
    if plan.get("skipped_merges"):
        lines.extend(
            [
                "",
                "## Skipped Baxter-Sagart rendering overrides",
                "",
                "| Primary GSC | Secondary GSC IDs | Reason |",
                "| --- | --- | --- |",
            ]
        )
        for merge in plan["skipped_merges"]:
            lines.append(
                f"| `{merge.get('primary_gsc_id', '-')}` | `{', '.join(merge.get('secondary_gsc_ids') or [])}` | `{merge.get('reason', '-')}` |"
            )
    return "\n".join(lines) + "\n"


def format_graph_inventory_for_report(graphs: list[str]) -> str:
    if not graphs:
        return "—"
    return ", ".join(graphs)


def collect_baxter_sagart_secondary_render_decisions(
    entries: list[dict[str, Any]],
    plan: dict[str, Any],
) -> list[dict[str, Any]]:
    entry_by_id = {entry["id"]: entry for entry in entries}
    decisions: list[dict[str, Any]] = []
    for merge in plan.get("merges") or []:
        primary_id = merge.get("primary_gsc_id")
        primary_entry = entry_by_id.get(primary_id)
        if not primary_entry:
            continue
        for secondary_id in merge.get("secondary_gsc_ids") or []:
            secondary_entry = entry_by_id.get(secondary_id)
            if not secondary_entry:
                continue
            unique_candidates, duplicate_candidates, overlap = select_secondary_unique_candidates(
                primary_entry,
                secondary_entry,
            )
            decisions.append(
                {
                    "primary_gsc_id": primary_id,
                    "secondary_gsc_id": secondary_id,
                    "status": merge.get("status") or "-",
                    "primary_head_graph": resolve_entry_head_graph(primary_entry),
                    "secondary_head_graph": resolve_entry_head_graph(secondary_entry),
                    "primary_graph_inventory": overlap["primary_graphs_sorted"],
                    "secondary_graph_inventory": overlap["secondary_graphs_sorted"],
                    "secondary_unique_graphs": overlap["unique_graphs_sorted"],
                    "secondary_duplicate_graphs": overlap["duplicate_graphs_sorted"],
                    "secondary_sub_block_rendered": bool(unique_candidates),
                    "secondary_cross_reference_compact": True,
                    "unique_candidate_count": len(unique_candidates),
                    "duplicate_candidate_count": len(duplicate_candidates),
                    "source_locator": compact_source_locator_text_for_merge(merge),
                }
            )
    return decisions


def render_baxter_sagart_grouping_dedup_audit_report(
    entries: list[dict[str, Any]],
    plan: dict[str, Any],
) -> str:
    decisions = collect_baxter_sagart_secondary_render_decisions(entries, plan)
    lines = [
        "# Baxter-Sagart grouping dedup audit",
        "",
        f"- Active rendered groupings audited: {len(plan.get('merges') or [])}",
        "- Rendering model: combined analytic series under primary Schuessler IDs with duplicate visible graphs suppressed.",
        "- Secondary entry style: compact Schuessler cross-reference (no headword-style root/body rendering).",
        "",
        "| Primary GSC ID | Secondary GSC ID | Primary head graph | Secondary head graph | Primary graph inventory | Secondary graph inventory | Unique secondary graphs | Duplicate secondary graphs | Secondary sub-block rendered | Secondary cross-reference compact |",
        "| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |",
    ]
    for decision in decisions:
        lines.append(
            "| `{}` | `{}` | `{}` | `{}` | {} | {} | {} | {} | `{}` | `{}` |".format(
                decision["primary_gsc_id"],
                decision["secondary_gsc_id"],
                decision["primary_head_graph"],
                decision["secondary_head_graph"],
                format_graph_inventory_for_report(decision["primary_graph_inventory"]).replace("|", "/"),
                format_graph_inventory_for_report(decision["secondary_graph_inventory"]).replace("|", "/"),
                format_graph_inventory_for_report(decision["secondary_unique_graphs"]).replace("|", "/"),
                format_graph_inventory_for_report(decision["secondary_duplicate_graphs"]).replace("|", "/"),
                "yes" if decision["secondary_sub_block_rendered"] else "no",
                "yes" if decision["secondary_cross_reference_compact"] else "no",
            )
        )
    if decisions:
        lines.extend(
            [
                "",
                "## Rendering decisions by pair",
                "",
            ]
        )
        for decision in decisions:
            lines.extend(
                [
                    f"### `{decision['primary_gsc_id']} + {decision['secondary_gsc_id']}`",
                    "",
                    f"- Secondary unique candidate units rendered: {decision['unique_candidate_count']}",
                    f"- Secondary duplicate candidate units suppressed: {decision['duplicate_candidate_count']}",
                    f"- Compact source locator: {decision['source_locator'] or '—'}",
                    "",
                ]
            )
    return "\n".join(lines) + "\n"


def render_baxter_sagart_rendering_report(
    entries: list[dict[str, Any]],
    tex_path: Path,
    overrides_path: Path,
    *,
    bs_rendering_overrides: dict[str, Any] | None = None,
    bs_rendering_plan: dict[str, Any] | None = None,
) -> str:
    entry_by_id = {entry["id"]: entry for entry in entries}
    plan = bs_rendering_plan or build_baxter_sagart_rendering_plan(entries, bs_rendering_overrides)
    merges = plan.get("merges") or []
    decisions = collect_baxter_sagart_secondary_render_decisions(entries, plan)
    lines = [
        "# Baxter-Sagart rendering pilot report",
        "",
        f"- Generated TeX file: `{tex_path}`",
        f"- Override source file: `{overrides_path}`",
        f"- Active rendering merges: {len(merges)}",
        "- Rendering model: primary analytic series + deduped secondary material + concluding grouping note.",
        "- Primary note position: after any unique secondary material.",
        "- Secondary entry style: compact Schuessler cross-reference (no large head graph or root/body line).",
        f"- Skipped overrides: {len(plan.get('skipped_merges') or [])}",
        "",
        "| Primary GSC ID | Secondary GSC ID | Status | Unique secondary graphs rendered under primary | Duplicate secondary graphs suppressed | Secondary sub-block rendered | Secondary cross-reference style | Compact source locator |",
        "| --- | --- | --- | --- | --- | --- | --- | --- |",
    ]
    for decision in decisions:
        lines.append(
            "| `{}` | `{}` | `{}` | {} | {} | `{}` | `{}` | {} |".format(
                decision["primary_gsc_id"],
                decision["secondary_gsc_id"],
                decision["status"],
                format_graph_inventory_for_report(decision["secondary_unique_graphs"]).replace("|", "/"),
                format_graph_inventory_for_report(decision["secondary_duplicate_graphs"]).replace("|", "/"),
                "yes" if decision["secondary_sub_block_rendered"] else "no",
                "compact-cross-reference" if decision["secondary_cross_reference_compact"] else "legacy-entry",
                (decision["source_locator"] or "—").replace("|", "/"),
            )
        )

    if merges:
        lines.extend(
            [
                "",
                "## Root and numbering checks",
                "",
                "| Entry | Display root in source data | Heading character |",
                "| --- | --- | --- |",
            ]
        )
        for merge in merges:
            primary_id = merge["primary_gsc_id"]
            primary_entry = entry_by_id.get(primary_id)
            if primary_entry:
                lines.append(
                    f"| `{primary_id}` | `{entry_display_root(primary_entry) or '-'}` | `{resolve_entry_heading_character(primary_entry)}` |"
                )
            for secondary_id in merge.get("secondary_gsc_ids") or []:
                secondary_entry = entry_by_id.get(secondary_id)
                if secondary_entry:
                    lines.append(
                        f"| `{secondary_id}` | `{entry_display_root(secondary_entry) or '-'}` | `{resolve_entry_heading_character(secondary_entry)}` |"
                    )

    if plan.get("skipped_merges"):
        lines.extend(
            [
                "",
                "## Skipped overrides",
                "",
                "| Primary GSC ID | Secondary GSC IDs | Reason |",
                "| --- | --- | --- |",
            ]
        )
        for merge in plan["skipped_merges"]:
            lines.append(
                f"| `{merge.get('primary_gsc_id', '-')}` | `{', '.join(merge.get('secondary_gsc_ids') or [])}` | `{merge.get('reason', '-')}` |"
            )
    return "\n".join(lines) + "\n"


def render_rhyme_section_heading_report(entries: list[dict[str, Any]], tex_path: Path) -> str:
    entries = sort_entries(entries)
    rhyme_groups = group_entries_by_rhyme_section(entries)
    subsection_hints = section_subsection_hints_by_section(entries)
    lines = [
        "# Rhyme-section heading evidence",
        "",
        f"- Generated TeX file: `{tex_path}`",
        "- Legacy generated labels are shown for comparison; the printed headings use the curated Nathan-style labels below.",
        "- Source labels are extracted from Schuessler's section-heading pages and treated cautiously when OCR is noisy.",
        "- Dominant OC patterns are counted from the section's imported OC evidence and compared against the source heading.",
        "",
        "| Section | Current generated label (legacy rule) | Schuessler/source label | Confidence | Notes |",
        "| --- | --- | --- | --- | --- |",
    ]
    for section, group_entries in rhyme_groups:
        section_label = "unnumbered" if section is None else f"{section:02d}"
        legacy_heading = format_legacy_rhyme_section_heading(
            section,
            group_entries,
            subsection_hints=subsection_hints,
        )
        source_label, confidence, source_source = extract_section_source_label(group_entries)
        notes = heading_notes_for_section(section)
        if source_source and source_source != "source label unavailable":
            notes = f"{notes} Source: {source_source}.".strip()
        lines.append(
            f"| `{section_label}` | `{legacy_heading}` | `{source_label}` | `{confidence}` | {notes or ''} |"
        )

    lines.extend(
        [
            "",
            "| Section | Dominant OC rhyme pattern(s) | Proposed Nathan-style label | Evidence count | Exceptions / notes |",
            "| --- | --- | --- | ---: | --- |",
        ]
    )
    for section, group_entries in rhyme_groups:
        section_label = "unnumbered" if section is None else f"{section:02d}"
        ranked_patterns, evidence_count = dominant_oc_rhyme_patterns(group_entries)
        dominant_text = "; ".join(
            f"`{pattern}` ({count})" for pattern, count in ranked_patterns[:3]
        ) if ranked_patterns else RHYME_LABEL_FALLBACK
        final_label = format_rhyme_section_heading(section, group_entries)
        final_label = final_label.split(". ", 1)[1] if ". " in final_label else final_label
        notes = heading_notes_for_section(section)
        if section == 19:
            notes = (notes + " Legacy tex subsection hint `-ay` is not used in the final heading.").strip()
        lines.append(
            f"| `{section_label}` | {dominant_text} | `{final_label}` | {evidence_count} | {notes or ''} |"
        )
    return "\n".join(lines) + "\n"


def write_output(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Render curated series packets to a review TeX file.")
    parser.add_argument("--input-dir", default=None, help="Explicit historical or experimental curation directory; by default use the effective canonical state.")
    parser.add_argument("--main-tex", default=DEFAULT_MAIN_TEX)
    parser.add_argument("--semantic-json", default=DEFAULT_SEMANTIC_JSON)
    parser.add_argument("--bs-rendering-overrides", default=DEFAULT_BS_RENDERING_OVERRIDES)
    parser.add_argument("--output", default=DEFAULT_OUTPUT)
    parser.add_argument("--report-out", default=DEFAULT_REPORT)
    parser.add_argument("--heading-report-out", default=DEFAULT_HEADING_REPORT)
    parser.add_argument("--bs-rendering-report-out", default=DEFAULT_BS_RENDERING_REPORT)
    parser.add_argument("--bs-dedup-audit-report-out", default=DEFAULT_BS_DEDUP_AUDIT_REPORT)
    parser.add_argument("--ids", nargs="+", default=None)
    return parser


def main() -> int:
    args = build_parser().parse_args()
    if args.input_dir is not None:
        entries = [
            load_curated_entry(Path(args.input_dir) / f"{gsc_id}.json")
            for gsc_id in (args.ids or DEFAULT_IDS)
        ]
    else:
        # Import locally: build_book itself imports this renderer.  Construct
        # the same numbered, scoped state used by the canonical book rather
        # than previewing stale pre-reconciliation curation.
        import build_book

        curation = Path("data/entries/canonical_curation")
        records = build_book.build_authoritative_records(
            Path(args.main_tex), Path("data/entries/integrated_series_manifest.json"), curation,
            Path(build_book.build_integrated_series.DEFAULT_PILOT_SOURCE),
        )
        build_book.apply_effective_editorial_state(records, curation)
        by_id = {record['id']: record['curated_entry'] for record in records
                 if record.get('curated_entry')}
        ids = args.ids if args.ids is not None else list(by_id)
        missing = [gsc_id for gsc_id in ids if gsc_id not in by_id]
        if missing:
            raise ValueError(f"No active canonical curated entry for: {', '.join(missing)}")
        entries = [by_id[gsc_id] for gsc_id in ids]
    semantic_data = load_semantic_items(Path(args.semantic_json))
    bs_rendering_overrides_path = Path(args.bs_rendering_overrides)
    bs_rendering_overrides = load_baxter_sagart_rendering_overrides(bs_rendering_overrides_path)
    bs_rendering_plan = build_baxter_sagart_rendering_plan(entries, bs_rendering_overrides)
    write_output(
        Path(args.output),
        render_document(
            entries,
            Path(args.main_tex),
            semantic_data,
            bs_rendering_overrides=bs_rendering_overrides,
        ),
    )
    write_output(
        Path(args.report_out),
        render_report(entries, Path(args.output), bs_rendering_plan=bs_rendering_plan),
    )
    write_output(
        Path(args.heading_report_out),
        render_rhyme_section_heading_report(entries, Path(args.output)),
    )
    write_output(
        Path(args.bs_rendering_report_out),
        render_baxter_sagart_rendering_report(
            entries,
            Path(args.output),
            bs_rendering_overrides_path,
            bs_rendering_overrides=bs_rendering_overrides,
            bs_rendering_plan=bs_rendering_plan,
        ),
    )
    write_output(
        Path(args.bs_dedup_audit_report_out),
        render_baxter_sagart_grouping_dedup_audit_report(entries, bs_rendering_plan),
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
