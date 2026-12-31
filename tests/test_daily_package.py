import unittest
from automation.generate_daily_package import validate

def story(kind, title, count, text="यह एक नई हिंदी कहानी है।"):
    return {"format":kind,"title":title,"scenes":[
        {"location":"बगीचा","visual_description":"दोस्त दौड़ते हैं और गेंद पकड़ते हैं।",
         "dialogue":[{"speaker":"Golu","text":text* (100 if kind=="full" else 14)}]}
        for _ in range(count)
    ]}

class DailyPackageTests(unittest.TestCase):
    def package(self):
        return {"date":"2026-12-31",
          "characters":[{"name":"Golu"},{"name":"Mili"},{"name":"Chiku"}],
          "videos":[story("full","कहानी एक",12),story("short","कहानी दो",4),
                    story("full","कहानी तीन",12),story("short","कहानी चार",4)]}
    def test_valid_four_video_package(self):
        self.assertEqual(len(validate(self.package(),{})["videos"]),4)
    def test_rejects_previous_day_character_reuse(self):
        with self.assertRaisesRegex(ValueError,"reuses previous-day"):
            validate(self.package(),{"previous_character_names":["Golu"]})
    def test_rejects_duplicate_titles(self):
        p=self.package(); p["videos"][1]["title"]=p["videos"][0]["title"]
        with self.assertRaisesRegex(ValueError,"unique"):
            validate(p,{})
    def test_rejects_wrong_scene_count(self):
        p=self.package(); p["videos"][0]["scenes"]=p["videos"][0]["scenes"][:3]
        with self.assertRaises(ValueError):
            validate(p,{})

if __name__=="__main__": unittest.main()
