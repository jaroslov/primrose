"""Writing workshops from selected Webster and Gardiner passages."""
import json
from pathlib import Path

BOOKS = {
    'composition': ('English: Composition and Literature', 'W. F. Webster', 'writing/composition.json'),
    'argument': ('The Making of Arguments', 'J. H. Gardiner', 'writing/argument.json'),
}
SOURCES = {
    'composition': 'https://www.gutenberg.org/files/28097/28097-h/28097-h.htm',
    'argument': 'https://www.gutenberg.org/cache/epub/13089/pg13089-images.html',
}
GUIDES = {
    'composition': ('Writing with detail', 'Choose what a reader will notice.',
                    'Describe your kitchen to a mouse. What suddenly looks enormous?',
                    'Try changing the height of the observer.',
                    'Name the detail that shaped your impression. Invite a different reading.'),
    'argument': ('Rhetoric and argument', 'Make a case a thoughtful skeptic can take seriously.',
                 'What could make a fair person disagree with you?',
                 'Try to make their case so well they would accept your account.',
                 'Assess reasoning independently of your own view. Reward honest changes of mind.'),
}
# The level sets the standard of evidence for each prompt. No age inference.
LEVELS = {
    'Starting out': 'Use everyday language. A few connected sentences and a concrete example can be enough.',
    'Developing': 'Connect ideas across a paragraph or more. Show how a specific detail supports the point.',
    'Stretch': 'Develop a sustained piece. Explore a tension or alternative and make a deliberate choice about its effect.',
}
SCENES = (
    'an empty playground','a bus stop in the rain','a kitchen before a party',
    'the last day of camp','a noisy lunchroom','a quiet street after a storm',
    'a game with one minute left','a dog waiting by the door','a library after dark',
    'a backstage curtain','a crowded skating rink','a long walk home',
)
QUESTIONS = (
    'Should kids choose all their own reading?', 'Should a quiet street close for games on Saturdays?',
    'Should a school trade some parking for a playground?', 'Should students design their own classes?',
    'Should team practice count as schoolwork?', 'Should a school day begin later?',
    'Should a library lend tools as well as books?', 'Should a park have a space just for dogs?',
    'Should a team give everyone equal playing time?', 'Should a class keep a pet?',
    'Should a town turn an empty lot into a garden?', 'Should the school paper publish anonymous letters?',
)
# Three moves per assignment, each assessed on two observable criteria.
LESSONS = {
    'composition': [
        ('viewpoint','One scene, two observers',
         'A skater sees smooth ice. The caretaker sees a crack. What did each person hope to find?',
         'Keep the facts steady. Change what the observer notices and what they leave out.',
         [('Imagine {topic}. Pick two observers. What does each want?', 'Two distinct observers.', 'A motive for each.'),
          ('Show the moment through one pair of eyes, then the other.', 'Recognizable shared event.', 'Different telling details.'),
          ('Point to one difference. What does it tell us about the observer?', 'Names a choice.', 'Connects it to a motive.')]),
        ('impression','A paragraph with a hidden feeling',
         'Meredith makes the stars tremble and retreat. What feeling do those verbs suggest to you?',
         'Read the moon passage. A reader can feel a change in the scene without being told what to feel.',
         [('Pick a feeling for {topic}. Jot down two clues a reader might notice.', 'An intended effect.', 'Two concrete clues.'),
          ('Write a paragraph that lets us guess the feeling. Leave its name out.', 'Details carry the mood.', 'The paragraph holds together.'),
          ('Name the feeling in a note. Which words give it away? What else might a reader feel?', 'Points to specific language.', 'Offers a plausible second reading.')]),
        ('revision','Change what the reader sees',
         '“She walked in” could become “She edged in” or “She burst in.” Which version makes you expect trouble?',
         'Read both versions aloud. Keep the version that better serves your purpose, even if it is the first one.',
         [('Bring a paragraph of your own or draft one about {topic}. Include the original.', 'A complete moment.', 'An identifiable focus.'),
          ('Try a new version. Change a verb and cut or move a detail.', 'Purposeful verb choice.', 'Meaningful change to detail or order.'),
          ('Which version would you keep? Point to a change and tell us what it does.', 'Compares versions.', 'Explains a reader effect.')]),
    ],
    'argument': [
        ('audience','One request, two readers',
         '“We could play here” and “We could keep balls away from traffic” might win over different people.',
         'Gardiner asks what would change if the same argument went to students and teachers. Try it with your own readers.',
         [('{topic} Pick a position to try. Who could help and who might hesitate?', 'A clear request.', 'Readers with distinct interests.'),
          ('Write a short pitch to each reader. Keep the request the same.', 'Consistent request.', 'Reason or tone fits each reader.'),
          ('Quote a change you made. Why might it matter to that reader?', 'Identifies a deliberate change.', 'Explains its likely effect.')]),
        ('fairness','Make both cases',
         'A longer lunch gives friends time together. It might also make someone miss the last bus. What would you check?',
         'Give each side a reason its supporters would recognize. You can leave the question open.',
         [('{topic} What could both sides agree on? What is still uncertain?', 'Identifies common ground.', 'Distinguishes uncertainty.'),
          ('Make the strongest case you can for each side. Give each a real example or a clearly imagined one.', 'A plausible case for each.', 'Examples support both cases.'),
          ('What could you find out that might change your mind? How would you check?', 'A relevant question.', 'A feasible way to investigate.')]),
        ('essay','A short essay for a skeptic',
         'A good objection can change a proposal. “Close the street” might become “Try one car-free hour with emergency access.”',
         'Read the objection as its strongest supporter would. You may defend, narrow or abandon the idea. Choose your own form.',
         [('{topic} Before choosing, sketch the best reason on each side.', 'A fair reason for one side.', 'A credible competing reason.'),
          ('Write a short essay to someone who might disagree. Use an example and show why it matters.', 'A discernible position with support.', 'Explains how the example supports the claim.'),
          ('In the essay or a note, answer the strongest objection. Where would your answer stop working?', 'Engages the real objection.', 'Acknowledges a limit or trade-off.')]),
    ],
}


def inventory(course):
    source = Path(__file__).resolve().parents[1]/'assets/sources'/BOOKS[course][2]
    excerpts = json.loads(source.read_text())
    if len(excerpts)!=len(LESSONS[course]):
        raise ValueError('Expected one passage per workshop')
    return [dict(lesson=i, skill=row[0], title=row[1], note=row[3], source=SOURCES[course], **excerpt)
            for i,(row,excerpt) in enumerate(zip(LESSONS[course],excerpts),1)]


def rooms(course, entries):
    for entry, (key,title,example,note,moves) in zip(entries,LESSONS[course]):
        topics = SCENES if course=='composition' else QUESTIONS
        yield dict(key=key,title=title,lesson=entry['lesson'],source=entry['source'],
                   example=example,parent=note,writing=LEVELS,
                   direction='Use the suggestion or your own topic. Write by hand or type below. Choose your own form.',
                   sheets=[[(prompt.format(topic=topic),'Use evidence from the response.',one,two)
                            for prompt,one,two in moves] for topic in topics])
