#!/usr/bin/env python3
"""Generate Geometry and Algebra 2 native practice."""
import argparse
import xml.etree.ElementTree as ET

from topics import generate_topics, emit
from compiler.proposals import W

LEVELS = {'Geometry':'Geometry', 'AlgII':'Algebra 2'}
TOPICS = {
    'Geometry-m1t1': ('euclidean','Geometric reasoning','objects logic conjectures','Which statements follow from the definitions?'),
    'Geometry-m1t2': ('coordinategeometry','Coordinate geometry','plane lines quadrilaterals triangles measurement','Label the coordinates before comparing slopes and lengths.'),
    'Geometry-m1t3': ('transformations','Transformations','translate sequences reflect rotate compose','Track each vertex through the transformations in order.'),
    'Geometry-m1t4': ('congruence','Symmetry and congruence','symmetry theorems applications','Match corresponding sides and angles in vertex order.'),
    'Geometry-m2t1': ('conjectures','Constructions and conjectures','circles quadrilaterals polygons triangles concurrency','What stays true when the figure changes size?'),
    'Geometry-m2t2': ('proofs','Geometric proofs','forms parallel polygons bisectors logic circles','Start with the givens and justify each conclusion.'),
    'Geometry-m2t3': ('triangleproofs','Using congruent triangles','segments chords quadrilaterals','Which triangles can you prove congruent?'),
    'Geometry-m3t1': ('similarity','Similarity','dilate criteria proportions means indirect partition','Keep corresponding lengths in the same order.'),
    'Geometry-m3t2': ('trigonometry','Right triangle trigonometry','ratios tangent sine complements','Label the sides relative to the reference angle.'),
    'Geometry-m4t1': ('circlegeometry','Circle geometry','chords similarity sectors equations points','Locate the center and mark the known radii and angles.'),
    'Geometry-m4t2': ('spatial','Three-dimensional figures','rotate sections volume surface','Sketch the base, height and any cross-section.'),
    'Geometry-m5t1': ('events','Compound probability','spaces andevents orevents compound','Which outcomes belong to both events?'),
    'Geometry-m5t2': ('conditional','Counting and probability','tables conditional counting trials expected','Identify the possible outcomes before assigning probabilities.'),
    'AlgII-m1t1': ('absolute','Absolute value functions','define transform solve','Treat absolute value as distance from a reference point.'),
    'AlgII-m1t2': ('matrices','Systems and matrices','systems optimize matrices inverse','Check solutions against every original constraint.'),
    'AlgII-m2t1': ('quadraticforms','Quadratic functions','forms write solve complex','Which form makes the vertex or zeros easiest to see?'),
    'AlgII-m2t2': ('conics','Quadratic relationships','inequalities systems modeling parabola','Sketch the curves and label the points that satisfy the conditions.'),
    'AlgII-m3t1': ('cubicmodels','Modeling and cubic functions','model shapes cubic decompose','Start with the parent function and trace the changes.'),
    'AlgII-m3t2': ('cubics','Cubic functions','symmetry transformations attributes','Compare the values at opposite inputs.'),
    'AlgII-m3t3': ('polynomialroots','Polynomial operations and zeros','operations factor division roots','Check a possible zero by substitution.'),
    'AlgII-m4t1': ('rationalfunctions','Rational functions','intro transformations asymptotes operations equations applications','Record excluded inputs before simplifying.'),
    'AlgII-m4t2': ('powerfunctions','Powers and inverses','inverse radicals transformations composition','Check the input and output restrictions at each step.'),
    'AlgII-m4t3': ('radicals','Radical equations','simplify solve model','Check each candidate in the original equation.'),
    'AlgII-m5t1': ('exponentials','Exponential and logarithmic functions','compare properties transformations modeling logs shifts','Identify the base and the quantities that change by a constant factor.'),
    'AlgII-m5t2': ('logarithms','Logarithms and models','expressions exponential logarithmic applications models','Rewrite in equivalent exponential form and check the domain.'),
}

# Physical student PDF page and three grading groups in catalog lesson order.
# The assignment index supplies the remaining practice pages separately.
GEOMETRY = {
    'm1t1': [(60,'Write/1/2'),(78,'Write/Practice 1/Practice 2'),(96,'Write 1–2/Write 3–4/Practice 1')],
    'm1t2': [(126,'Write/1 construction/1 justification'),(146,'Write/1 slopes/1 parallelism and explanation'),
             (176,'Write/1a/1b'),(196,'Write/1a side lengths/1a classification'),(234,'Write/1a/1b')],
    'm1t3': [(268,'Write 1–2/Write 3/Practice 1'),(282,'Write/1 plot vertices/1 connect and label'),
             (308,'Write/1a/1b'),(332,'Write/1a–b/1c–d'),(346,'Write/1 first sequence/1 second sequence')],
    'm1t4': [(374,'Write/1a–b/1c–d'),(401,'1a/1b/2a–b'),(414,'Write/1a–b/1c–d')],
    'm2t1': [(446,'Write 1–3/Write 4–6/Write 7–10'),(470,'Write/Practice 1/Practice 2a'),
             (484,'Write/1a/1b'),(502,'Write/1a/1b'),(522,'Write 1–2/Write 3–4/Practice 1a')],
    'm2t2': [(560,'Write/Practice 1/Practice 2'),(588,'Write 1/Write 2/Write 3–4'),
             (606,'Write/1a–b/1c–d'),(630,'Write/1a–b/1c–d'),(655,'1a/1b–c/1d–e'),
             (690,'Write/1a–c/1d–f')],
    'm2t3': [(718,'Write/1a/1b'),(738,'Write 1–2/Write 3–4/Write 5–6'),(772,'Write 1–2/Write 3/Practice 1')],
    'm3t1': [(62,'Write/1a/1b'),(80,'Write/1a/1b'),(114,'Write/1a/1b'),(130,'Write 1–2/Write 3–4/Practice 1'),
             (148,'Write/1 diagram/1 tree height'),(166,'Write/1a describe locations/1a plot A and B')],
    'm3t2': [(196,'Write/1a/1b'),(214,'Write/1a–b/1c'),(242,'Write 1/Write 2/Practice 1a'),(264,'Write/Practice 1/2a')],
    'm4t1': [(294,'Write/1 chord equation/1 length and explanation'),(314,'Write/1/2'),(338,'Write/1a/1b'),
             (355,'1a/1b/1c'),(370,'Write/1a/1b–c')],
    'm4t2': [(400,'Write/1a/1b'),(416,'Write/1a–b/1c–d'),(438,'Write 1/Write 2/Practice 1'),(462,'Write/1a/1b')],
    'm5t1': [(506,'Write 1–3/Write 4–6/Write 7–8'),(528,'Write/1a/1b–c'),(550,'Write/1a/1b'),(564,'Write/1a/1b–c')],
    'm5t2': [(594,'Write 1–2/Write 3–5/Practice 1'),(614,'Write/1a–b/1c–d'),(642,'Write/1a/1b'),
             (664,'Write/1a/1b–c'),(680,'Write 1/Write 2/Practice 1a')],
}


def geometry_page(row, node, student, hint):
    page, labels = GEOMETRY[row['topic']][int(row['lesson'])-1]
    student.set('exercise',str(page))
    work = ET.SubElement(node,W+'work',kind='placeholder')
    ET.SubElement(work,W+'objective').text = hint
    ET.SubElement(work,W+'probe').text = 'Explain your approach to '+row['title'].lower()+'.'
    for i,label in enumerate(labels.split('/'),1):
        criterion = ('Check the definition or explanation against the stated geometric relationships.'
                     if label.startswith('Write') else
                     'Check the result and the reasoning or diagram requested on the source page.')
        ET.SubElement(work,W+'item',id=str(i),answer=criterion).text = label


def model(level,topic):
    if level=='Geometry':
        from compiler.proposals_algebra import geo_applied, geo_coordinate, geo_proofs
        if topic in geo_coordinate.ROOMS:
            return geo_coordinate
        return geo_applied if topic.startswith(('m4','m5')) else geo_proofs
    from compiler.proposals_algebra import algii_first, algii_last
    return algii_first if topic.startswith(('m1','m2','m3')) else algii_last


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--course',choices=LEVELS)
    mode=parser.add_mutually_exclusive_group()
    mode.add_argument('--check',action='store_true')
    mode.add_argument('--write',action='store_true')
    args=parser.parse_args()
    emit(generate_topics(TOPICS,args.course,LEVELS,model,{"Geometry":geometry_page}),args,parser)
