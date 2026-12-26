"""Grade 8 real numbers and financial mathematics. Monetary amounts are hypothetical."""
from decimal import Decimal, ROUND_HALF_UP
from fractions import Fraction
from random import Random


def money(value):
    return f"${Decimal(value).quantize(Decimal('.01'), rounding=ROUND_HALF_UP):,.2f}"


def generate(course,room,seed):
    r = Random(f'{course}/{room}/{seed}')
    if course=='realnumbers':
        n=r.randint(2,12)
        m=r.randint(2,9)
        a=n*n+r.randint(1,2*n)
        if room=='sorting':
            return [
                (f'Sort −{n}, 0, {m}/10, {n} and √{a} into integers and nonintegers. Explain your rule.',
                 f'Integers: −{n}, 0, {n}. The proper fraction and irrational root are not integers.',[]),
                (f'Which are rational: √{a}, √{n*n}, −{m}/3? Justify each choice.',
                 f'√{n*n} = {n} and −{m}/3 are rational. {a} is not a perfect square.',[]),
                (f'Order √{a}, −{m}, {n+1}, {n}, 0 from least to greatest. Show how you placed the radical.',
                 f'−{m}, 0, {n}, √{a}, {n+1}. Bound the radical using consecutive squares.',[])]
        if room=='rational':
            numerator=r.choice([1,3,5,7])
            return [
                (f'Write {numerator}/8 as a decimal. Why does it terminate?',
                 f'{numerator/8}. The denominator is a power of 2.',[]),
                (f'The digit {m} repeats forever in 0.{m}{m}{m}… . Use 10x − x to write this number as a reduced fraction.',
                 f'9x = {m}, so x = {Fraction(m,9)}. The repeating tails cancel.',[]),
                (f'Is √{a} rational? Locate it between consecutive integers and justify.',
                 f'{n} < √{a} < {n+1}. Irrational because {a} is an integer but not a perfect square.',[])]
        if room=='sets':
            return [
                (f'Classify −√{n*n} in the smallest set: natural, whole, integer, rational, irrational. Explain.',
                 f'−{n} is an integer. A negative number is not whole or natural.',[]),
                (f'Give an integer and a noninteger rational number strictly between {m} and {m+2}. Explain.',
                 f'Integer {m+1}. Example rational {m+0.5} = {2*m+1}/2. Check both bounds.',[]),
                (f'Place √{a} among the real number sets and compare it with {n}. Justify both.',
                 f'Irrational real, since {a} is not square. Greater than {n} since {a} > {n*n}.',[])]
        if room=='notation':
            digits=r.randint(101,999)
            c=Decimal(digits)/100
            e=r.randint(3,8)
            return [
                (f'Write {digits*10**m:,} in scientific notation. Show the decimal shift.',
                 f'{c} × 10^{m+2}. Move left {m+2} places to get a coefficient in [1, 10).',[]),
                (f'Write {c} × 10^(−{e}) in decimal form and explain the direction.',
                 f'{c.scaleb(-e):f}. Divide by ten {e} times.',[]),
                (f'Is {digits} × 10^{n} in scientific notation? Rewrite it in standard scientific notation.',
                 f'No, the coefficient is too large. {c} × 10^{n+2} preserves the value.',[])]
    if course=='finance':
        principal=r.randint(4,20)*100
        pct=r.randint(2,8)
        rate=Decimal(pct)/100
        years=r.randint(2,5)
        if room=='interest':
            simple=principal*(1+rate*years)
            compound=principal*(1+rate)**years
            return [
                (f'Deposit ${principal} at {pct}% simple interest per year. Find the balance after {years} years.',
                 f'Interest {money(simple-principal)}. Add the principal for {money(simple)}.',[]),
                ('Use the same deposit, rate and term, compounded annually instead. Round only the final balance to cents.',
                 f'Multiply by {1+rate} each year. Balance {money(compound)}.',[]),
                ('Which earns more? Find the difference to the nearest cent and explain the cause.',
                 f'Compound by {money(compound-simple)}. Earlier interest also earns interest.',[])]
        if room=='loans':
            price=principal*5
            a=price//24+30
            b=price//36+35
            return [
                (f'Borrow ${price}. Plan A has 24 payments of ${a}. With no fees, find total paid and interest.',
                 f'24 × {a} = {money(24*a)}. Subtract principal for {money(24*a-price)} interest.',[]),
                (f'Plan B has 36 payments of ${b} for the same loan. Which plan costs less overall, and by how much?',
                 f'Plan B costs {money(36*b)}. A saves {money(36*b-24*a)}.',[]),
                (f'With ${b+5} available each month, which plan fits? Explain the trade-off.',
                 f'Only B fits. Smaller monthly payments come with a higher total.',[])]
        if room=='calculators':
            balance=r.randint(3,18)*100
            monthly=r.randint(1,3)
            payment=r.randint(7,12)*10
            first=balance*monthly
            second=(balance*100+first-payment*100)
            interest=Decimal(second)*monthly/10000
            return [
                (f'A card owes ${balance}. Add {monthly}% monthly interest, then pay ${payment}. No fees or new spending. Find the balance.',
                 f'Interest {money(Decimal(first)/100)}. After payment {money(Decimal(second)/100)}.',[]),
                ('Repeat for month two. Round interest to cents before applying the payment. A calculator is allowed.',
                 f'Interest {money(interest)}. New balance {money(Decimal(second)/100+interest-payment)}.',[]),
                (f'If you paid only ${first//100} each month from the start, would the card ever be paid off? Explain.',
                 'No. That covers exactly one month of interest and never reduces the principal.',[])]
        if room=='education':
            fees=r.randint(4,10)*1000
            grant=r.randint(5,18)*100
            gap=fees-grant-principal
            return [
                (f'One year costs ${fees}. You have a ${grant} grant and ${principal} savings. How much remains? Show the calculation.',
                 f'Subtract both sources from the cost. Gap {money(gap)}.',[]),
                (f'Compare a scholarship for this gap with a loan at {pct}% simple interest for {years} years. No fees. Find total loan repayment.',
                 f'Scholarship needs no repayment. Loan principal plus interest totals {money(gap*(1+rate*years))}.',[]),
                (f'Instead, work {years*4} weeks at $15 per hour. Ignoring taxes, how many whole hours per week cover the gap?',
                 f'Divide {gap} by {years*4*15}. Round up to {-(-gap//(years*4*15))} hours per week.',[])]
    raise ValueError((course,room))
