Today I find several problems.It takes a lot of time to understand the topic and my problems.
For this reason, I can't deliver it on time.
But after a lot of efforts I finally solved everything.

Note:

	There is extra 2 file (sales_tools.py & raw_sales_week2.txt).
	I add this files so that anyone can run (item_report.py, to_csv.py and to_json) successfully.


The ans of level-3 question:

	CSV reads all values as strings, so we need float() to convert amount values into numbers.
    JSON preserves data types, so json.load() automatically reads numeric values as int or float.

