# microKanban

**Filed for later.** This is a proposal for a separate application. Primrose
can supply a worksheet and accept an assignment ID. Both applications
should remain useful on their own.

A learner or parent opening the list should immediately see what is late,
what is due today and what comes next. A teacher should be able to see
who still owes work and where to find each submission.

## Two views of the same work

Teachers publish a calendar per course. A learner subscribes to one or
more calendars. Show assignments, tests and quizzes on a conventional
calendar or a continuous list. Both views support one course or all courses.

Center the list on **now**. Put future deadlines above it and past deadlines
below it, nearest first in either direction. Keep completed items in place,
gray them out and add a check mark. Leave outstanding items at full contrast
and label overdue items. Time moves the boundary without anyone moving cards.

| Due | Course | Work | State |
|---|---|---|---|
| In 3 days | English | Essay | Open |
| Tomorrow | Chemistry | Quiz | Upcoming |
| **Now** | | | |
| An hour ago | Calculus | Integration by parts | ✓ Submitted |
| Yesterday | History | Primary sources | Late |

Learners can filter by done or due. Teachers can do the same by class,
assignment or learner. Selecting a submission opens its evidence. A parent
can review the learner's view with them.

## Schedule and private records

Give each assignment a stable UID. Preserve its original creation timestamp
and append revisions so a changed deadline never erases the earlier one.
Record expected start, subitems with their own deadlines, final due time,
time zone, resource and submission destination. Keep the actual turn-in
timestamp separate from the deadline.

For example, a teacher assigns an essay on Monday, expects work to start
Tuesday, requests an outline Wednesday and sets Friday as the deadline.
Moving the deadline to Monday should leave the original dates, completed
outline and any submissions intact.

Store completion, submission, receipt, grading and mastery separately.
For work requiring submission, show a learner's confirmed submission as
done while grading is pending. Opening an email draft proves nothing was
sent. Teachers need a roster and private receipts to distinguish missing
work from work received. Keep all individual records off the class feed.

## Interface with Primrose

1. Open the resource URL with the assignment UID. The resource could also
   be a book reference, a permission slip or another publisher's worksheet.
2. Primrose carries the UID into the saved PDF alongside its own worksheet
   and attempt IDs. A retry gets a fresh attempt ID for the same assignment.
3. Let the learner share the PDF to the teacher's designated destination.
   Start with email and explicit attachment import. Match the UID to the
   assignment and the sender to a learner. Flag ambiguous matches for review.

Prototype with a read-only iCalendar feed and private local records.
Use VTODO for deadlines and VEVENT for scheduled events. Test support in
real calendar clients before relying on CalDAV task synchronization or
iTIP replies. A subscription alone supplies no private return channel.

## First experiment

Try two courses, two learners, a revised deadline and one late submission.
Check that each learner sees only their own progress and the teacher can
reconcile both lists. Defer broader integration until this works.

Protocol references include [iCalendar](https://www.rfc-editor.org/rfc/rfc5545),
[CalDAV](https://www.rfc-editor.org/rfc/rfc4791),
[iTIP](https://www.rfc-editor.org/rfc/rfc5546) and
[iMIP](https://www.rfc-editor.org/rfc/rfc6047).
