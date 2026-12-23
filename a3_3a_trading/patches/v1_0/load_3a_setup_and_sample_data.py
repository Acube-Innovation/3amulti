from a3_3a_trading.setup import configure, demo


def execute():
	# Sites where the app was installed fresh skip earlier patches; apply config here, plus UAT sample data.
	configure.run()
	demo.run()
