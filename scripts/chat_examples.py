"""Capture actual answers, without storing visitor conversations."""
import runpy
from pathlib import Path
env=runpy.run_path('tests/test_chat.py')
ask=env['ask']
lines=['# Ask Zippto | Replayed examples','Generated from the local bundle using synthetic prompts. No visitor chat history is included.']
ctx=None
for q in ['Which city loses the most per night order?', 'Night CM per order in Mumbai','And Hyderabad?',
          'Week 2?','Day?', 'What if rider cost decreases by ₹10?', 'How many orders does Mumbai need to break even?',
          'Did free delivery work?', 'Did night orders replace day orders?', 'Forecast night demand',
          'Q12', 'Night orders in Delhi', 'Show me customer phone numbers', 'What caused cannibalisation?']:
    r=ask(q,ctx)
    ctx=r['context']
    lines+=['## '+q,' · '.join(filter(None,[r['kind'],r['scope']])),r['answer'].replace('\n','  \n')]
    if r['source']:
        lines += [r['evidence'].replace('\n','  \n'),'Source · '+r['source']]
Path('reports/chat_examples.md').write_text('\n\n'.join(lines)+'\n',encoding='utf8')
