from os import path

from setuptools import find_packages, setup

this_directory = path.abspath(path.dirname(__file__))
# Get contents of README
with open(path.join(this_directory, "README.md"), encoding="utf-8") as f:
    long_description = f.read()

install_requires = [
]

setup(
    name = "ecoflow_pvoutput",
    version = "0.1",
    url = "https://github.com/mw46d/ecoflow_pvoutput",
    author = "Marco Walther",
    author_email = "marco@sonic.net",
    description = "Prometheus [client] -> PVOutput pusher for Ecoflow Ocean Pro inverters",
    long_description = long_description,
    long_description_content_type = "text/x-markdown",
    package_dir = { "": "src" },
    packages = find_packages(where = "src"),
    zip_safe = False,
    include_package_data = True,
    install_requires = install_requires,
    setup_requires = install_requires,
    classifiers = [
        "License :: OSI Approved :: GPL",
        "Programming Language :: Python :: 3",
    ],
    entry_points = {
        "console_scripts": [
            "datalogger = ecoflow_pvoutput.datalogger:main",
            "PVOexporter = ecoflow_pvoutput.PVOexporter:main"
        ]
    },
)
