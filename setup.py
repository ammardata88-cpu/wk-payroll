from setuptools import setup, find_packages

with open("requirements.txt") as f:
	install_requires = f.read().strip().split("\n")

# get version from __version__ variable in wk_payroll/__init__.py
from wk_payroll import __version__ as version

setup(
	name="wk_payroll",
	version=version,
	description="Modern, wizard-based Payroll Management System for ERPNext v15",
	author="WK Payroll",
	author_email="support@example.com",
	packages=find_packages(),
	zip_safe=False,
	include_package_data=True,
	install_requires=install_requires,
)
