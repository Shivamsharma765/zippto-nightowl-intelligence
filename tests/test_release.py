import unittest
from streamlit.testing.v1 import AppTest

class Release(unittest.TestCase):
    def test_segments(self):
        app=AppTest.from_file('dashboard/release.py',default_timeout=50).run()
        def choose(label,value):
            next(s for s in app.selectbox if s.label==label).set_value(value).run()
            self.assertFalse(app.exception)
        self.assertEqual(app.metric[4].value,'₹13,940,154.26')
        self.assertEqual(app.metric[5].value,'85.72%')
        choose('Experiment group','Control')
        self.assertEqual(app.metric[0].value,'13,589')
        choose('Experiment group','Free delivery')
        self.assertEqual(app.metric[0].value,'15,754')
        choose('Hour band (IST)','04–05')
        self.assertIn('No deliveries',app.info[0].value)
        choose('Hour band (IST)','22–23')
        self.assertEqual(app.sidebar.radio[1].value,'Day')
        app.sidebar.radio[0].set_value('Store explorer').run()
        choose('City','Hyderabad')
        choose('Store','Store 04')
        self.assertEqual(app.metric[5].label,'Repeat rate')
        app.sidebar.radio[1].set_value('Night').run()
        self.assertFalse(app.exception)
        self.assertEqual(next(s for s in app.selectbox if s.label=='Hour band (IST)').value,'All hours in window')

    def test_public_journey(self):
        app=AppTest.from_file('dashboard/release.py',default_timeout=50).run()
        self.assertEqual(app.metric[0].value,'29,343')
        for page in ['Store explorer','Fee experiment','Daytime behaviour','Demand forecast','Ask the data','Unit economics']:
            app.sidebar.radio[0].set_value(page).run()
            self.assertFalse(app.exception,page)
            if page=='Daytime behaviour':
                self.assertEqual(app.metric[2].value,'₹263.46')
                app.selectbox[0].set_value('Day GMV (₹)').run()
                self.assertIn('-0.053',app.info[0].value)
            if page=='Demand forecast':
                self.assertEqual(app.metric[5].value,'−₹332,682.67')
                app.main.radio[0].set_value('80%').run()
                app.slider[0].set_value(20900).run()
                self.assertFalse(app.metric[5].value.startswith('−'))
                app.slider[1].set_value(-60).run()
                self.assertEqual(app.metric[6].value,'Unreachable')
            if page=='Ask the data':
                app.chat_input[0].set_value('Night orders in Mumbai').run()
                app.chat_input[0].set_value('And Hyderabad?').run()
                self.assertIn('5,061',app.session_state['messages'][1][1]['answer'])
        self.assertEqual(app.metric[0].value,'29,343')

if __name__=='__main__':
    unittest.main(verbosity=2)
