from streamlit.testing.v1 import AppTest
at=AppTest.from_file('dashboard/app.py',default_timeout=45).run()
def check(expected=None):
    assert not at.exception,at.exception
    if expected:
        assert at.metric[1].value==expected,ascii(at.metric[1].value)
def choose(label,value):
    widget=next(w for w in at.selectbox if w.label==label)
    widget.select(value).run()
    check()
check('−₹631,513.43')
choose('Refund treatment','Reverse 22%')
check('−₹714,893.05')
choose('Refund treatment','Full refund loss')
check('−₹1,010,511.71')
choose('Refund treatment','Cost sheet')
choose('City','Hyderabad')
check('−₹263,896.17')
at.radio[0].set_value('Store explorer').run()
check()
choose('Store','Store 01')
at.slider[0].set_range(1,1).run()
check()
choose('Store','Store 07')
assert len(at.info)==1
at.radio[1].set_value('Day').run()
check()
assert len(at.metric)==4
at.radio[0].set_value('Fee experiment').run()
check('0.7467')
print('Dashboard smoke checks passed')
