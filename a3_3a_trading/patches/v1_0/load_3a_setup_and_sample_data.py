from a3_3a_trading.setup import configure
from a3_3a_trading.setup.install import load_sample_data_if_enabled


def execute():
	configure.run()
	load_sample_data_if_enabled()
