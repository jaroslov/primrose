#!/usr/bin/env python3
"""Build Grade 6 and 7 workbooks from catalog lessons and seeded models."""
import argparse
from topics import generate_topics, emit
from compiler.proposals_algebra import six, seven, six_data

# Stable workbook and room IDs preserve saved work. A dash denotes an Equations room.
TOPICS = {
'6-m1t1': ('fractions','Factors and fractions','distribute factors parts benchmarks products division','Use equal parts to explain each fraction.'),
'6-m1t2': ('measures','Triangles and measurement','sides angles area volume','Which lengths are perpendicular? Label the units.'),
'6-m1t3': ('decimals','Rational numbers and decimals','order multiply divide','Estimate the size first, then check the decimal point.'),
'6-m2t1': ('ratioreasoning','Ratio reasoning','intro compare equivalent tables graphs representations','What does each part of the ratio measure?'),
'6-m2t2': ('percents','Understanding percents','equivalent estimate whole','Identify the quantity that represents 100%.'),
'6-m2t3': ('unitrates','Unit rates','convert unit represent','What amount corresponds to one unit?'),
'6-m3t1': ('signednumbers','Signed numbers','negative distance rational plane','Where is zero and what does each direction mean?'),
'6-m3t2': ('integers','Integer operations','models add sums subtract products','Predict the sign before computing.'),
'6-m4t1': ('expressions','Expressions','numeric variables equivalent verify','Which terms can you combine?'),
'6-m4t2': ('inverse','Equations and inequalities','balance - - stories inequalities','What operation preserves the relationship?'),
'6-m4t3': ('variables','Variables and graphs','dependence graphs equations speed coordinates','Name the input, output and units of each quantity.'),
'6-m4t4': ('accounts','Personal finance','checking cards reports careers college','Track money coming in and money going out separately.'),
'6-m5t1': ('displays','Data displays','questions plots histograms','How does each data value appear in the display?'),
'6-m5t2': ('summaries','Summarizing data','center quartiles analysis','Sort the data first and check the middle position.'),
'7-m1t1': ('circles','Circles','circumference area applications','Distinguish radius from diameter and length from area.'),
'7-m1t2': ('proportions','Rates and proportions','rates fractions proportions','Keep the units in the same order on both sides.'),
'7-m1t3': ('proportional','Proportional relationships','identify constant graphs representations','Is the ratio of output to nonzero input constant?'),
'7-m2t1': ('percentchange','Percents and scale','proportions tips taxes changes scale','Which quantity is the starting value?'),
'7-m2t2': ('budgets','Interest and budgets','interest worth budget','Separate current balances from changes over time.'),
'7-m3t1': ('rationaloperations','Rational expressions and operations','sums quotients simplify properties evaluate distribute','Use parentheses when substituting negative numbers.'),
'7-m3t2': ('equationmodels','Equation models','equal tiles numberline - inequalities','Show the same operation on both sides.'),
'7-m3t3': ('relationships','Representing relationships','tables modeling representations','Check one input in both representations.'),
'7-m4t1': ('chance','Simple probability','events models experimental simulation','List possible outcomes and identify the favorable ones.'),
'7-m4t2': ('compoundchance','Compound events','arrays trees probability simulation','Does the first event change the next set of choices?'),
'7-m4t3': ('populations','Samples and populations','random inference bars compare conclusions','Who is in the sample and who is in the population?'),
'7-m5t1': ('angles','Angle relationships','triangles pairs special','What is the total angle measure?'),
'7-m5t2': ('prisms','Prisms and pyramids','composite surface volume applications','Which faces are exposed? Distinguish square and cubic units.'),
}


def edition(grade):
    def model(level,topic):
        return seven if level=='7' else six_data if topic.startswith('m5') else six
    return generate_topics(TOPICS,grade,{'6':'Grade 6','7':'Grade 7'},model)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--grade',choices=['6','7'])
    mode=parser.add_mutually_exclusive_group()
    mode.add_argument('--check',action='store_true')
    mode.add_argument('--write',action='store_true')
    args=parser.parse_args()
    emit(edition(args.grade),args,parser)
