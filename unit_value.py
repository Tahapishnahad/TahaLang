class UnitValue:
    _instanse = None

    def __new__(cls):
        if cls._instanse is None:
            cls._instanse = super().__new__(cls)
        return cls._instanse

    def __str__(self):
        return "unit"

UNIT = UnitValue()