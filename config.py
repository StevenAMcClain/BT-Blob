""" This module will manage persistent configurations """

import json


class Config:
    """ Support for persistent configurations """

    def __init__(self, filename='LVRoom'):
        filename += '.config'
        self.filename = filename
        try:
            with open(filename) as file:     # , 'r', encoding='utf-8'
                self.data = json.load(file)        # returns JSON object as a dictionary
        except FileNotFoundError:
            # t = sys.exc_info()
            # print(f"no config: t={t}")
            print(f"Can't load config file named '{filename}'")
            self.data = {}

    def save(self):
        """ save: save all config data to JSON file """
        with open(self.filename, 'w', encoding='utf-8') as f:
            json.dump(self.data, f, ensure_ascii=False, indent=4)

    def set(self, name, value=0):
        """ set: name value   -- set config item (with name) to value """
        self.data[name] = value

    def get(self, name, default=0):
        """ get: name default   -- get named config value (returns default if named value does not exist """
        return self.data[name] if name in self.data else default
