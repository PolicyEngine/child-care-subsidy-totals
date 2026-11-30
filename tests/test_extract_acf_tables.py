import unittest

from openpyxl import Workbook

from scripts.extract_acf_tables import rows_below_header


class RowsBelowHeaderTests(unittest.TestCase):
    def setUp(self):
        self.sheet = Workbook().active
        self.sheet.append(["State", "Families", "Children"])

    def test_drops_footnote(self):
        data_row = ["Alabama", 1, 2]
        self.sheet.append(data_row)
        self.sheet.append(["1/ Note", "These figures are preliminary."])

        _, body = rows_below_header(self.sheet, "State")
        self.assertEqual(body, [data_row])

    def test_keeps_all_dash_data_row(self):
        data_row = ["American Samoa", "-", "-"]
        self.sheet.append(data_row)

        _, body = rows_below_header(self.sheet, "State")
        self.assertEqual(body, [data_row])

    def test_keeps_negative_values(self):
        data_rows = [["Alabama", -1, None], ["Alaska", None, -2.5]]
        for row in data_rows:
            self.sheet.append(row)

        _, body = rows_below_header(self.sheet, "State")
        self.assertEqual(body, data_rows)

    def test_flattens_header_line_break(self):
        self.sheet["C1"] = "Children\nserved"

        header, _ = rows_below_header(self.sheet, "State")
        self.assertEqual(header, ["State", "Families", "Children served"])

    def test_skips_row_with_blank_first_cell(self):
        self.sheet.append([None, 1, 2])

        _, body = rows_below_header(self.sheet, "State")
        self.assertEqual(body, [])
