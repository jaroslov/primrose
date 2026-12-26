"""Grade 6 data investigations. Each sample has an odd size and two equal halves."""
from random import Random

from fractions import Fraction


def generate(topic, room, seed):
    rng = Random(seed)
    a = rng.randrange(2, 32)
    b, c = rng.sample(range(1, 6), 2)
    values = [a, a+b, a+b, a+b+c, a+b+2*c, a+2*b+2*c, a+3*b+2*c]
    q1, mid, q3 = values[1], values[3], values[5]
    rng.shuffle(values)
    data = ', '.join(map(str, values))
    avg = Fraction(sum(values), 7)
    def task(prompt, answer, method):
        return prompt, f'{answer} | {method}', []
    if topic == 'm5t1':
        if room == '1':
            return [
                task(f'A class of {a+20} students studies reading times. Write a statistical question about them.',
                     'Example: How many minutes did each student read yesterday?', 'Expect varied numerical responses.'),
                task(f'To estimate reading time for all {a+20} students, why avoid asking only {b} book club members?',
                     'Club members may read more.', 'Explain selection bias.'),
                task(f'Describe how to randomly select {b+c} of the {a+20} students.',
                     'Draw different names from a complete roster at random.', 'Each student has an equal chance.')]
        if room == '2':
            return [
                task(f'Make a dot plot of these scores: {data}.', f'Two dots at {q1}, one at each other value.', 'Use a uniform scale.'),
                task(f'Find the mode of {data}.', q1, 'Identify the most frequent score.'),
                task(f'Find the range of {data}.', max(values)-a, 'Subtract minimum from maximum.')]
        counts = [rng.randint(1,5) for _ in range(3)]
        vals = [rng.randrange(i,i+5) for i,n in zip((0,5,10),counts) for _ in range(n)]
        rng.shuffle(vals)
        return [
            task('Draw a histogram with bins 0–4, 5–9, 10–14 for '+', '.join(map(str,vals))+'.',
                 str(counts), 'Use adjacent bars with the correct frequencies.'),
            task(f'Bins 0–4, 5–9, 10–14 have counts {counts}. How many values are at least 5?',
                 sum(counts[1:]), 'Add the last two frequencies.'),
            task(f'With bin counts {counts}, what fraction are in the first bin?',
                 Fraction(counts[0],sum(counts)), 'Divide by the total count.')]
    if room == '1':
        return [
            task(f'Find the mean of {data}.', avg, 'Divide the sum by seven.'),
            task(f'Find the median of {data}.', mid, 'Sort and take the fourth value.'),
            task(f'If every score rises by {b}, how do the mean and median change?', f'Both increase by {b}.', 'Explain the shift.')]
    if room == '2':
        return [
            task(f'Find the five-number summary of {data}. Exclude the median from both halves.',
                 f'{a}, {q1}, {mid}, {q3}, {max(values)}', 'Use the middle of each sorted half.'),
            task(f'Draw a box plot for {data}. Exclude the median from both halves.',
                 f'Box {q1} to {q3}, median {mid}.', f'Whiskers to {a} and {max(values)}.'),
            task(f'Given Q1 = {q1} and Q3 = {q3}, find the interquartile range.', q3-q1, 'Subtract Q1 from Q3.')]
    return [
        task(f'Seven students report walking times in minutes: {data}. Make a frequency table.',
             f'{q1} occurs twice, all others once.', 'Label minutes and counts.'),
        task(f'Walking times are {data} minutes. How many exceed {mid} minutes?', 3, 'Exclude times equal to the threshold.'),
        task(f'For times {data}, replace {max(values)} by {max(values)+70}. Compare the mean and median changes.',
             'Mean increases by 10, median stays fixed.', 'The sum rises by 70 and the middle rank stays fixed.')]
