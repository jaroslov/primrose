#!/usr/bin/env python3
"""Generate sets for 48 Grade 8 rooms alongside the shared Equations workbook."""
from algebra import run

MODULES = {
    1: [('eight_geometry','motions dilations anglefacts')],
    2: [('eight_models','steepness relations')],
    3: [('eight_models','scatter samples')],
    4: [('eight_models','inequalities intersections')],
    5: [('eight_numbers','realnumbers finance'), ('eight_geometry','righttriangles solids')],
}

if __name__=='__main__':
    run(MODULES)
