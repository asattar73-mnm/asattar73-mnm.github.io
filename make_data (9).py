#!/usr/bin/env python3
"""Writes leadctrm.data.json. Criteria, fixes and weights: leadctrm-gate1-criteria.md (approved 20 Nov 2026).
Why lines and references: leadctrm-gate2-evidence.md (approved). Page text drafted 20 Nov 2026 for Dr. Amri's review."""
import json, pathlib

def en(s):
    return {"en": s}

def crit(id, w, code, text, fix, why, cite, m=False):
    c = {"id": id, "weight": w, "code": code}
    if m:
        c["tags"] = ["m"]
    c.update({"text": en(text), "fix": en(fix), "why": {"en": why, "cite": cite}})
    return c

def readings(n, l, md, f):
    return {"none": en(n), "low": en(l), "mid": en(md), "full": en(f)}

C = [
    crit("c1", 3, "IG", "The goal describes a change for students, not an activity for staff.",
         "Rewrite the goal so it starts with \"Students will...\" and names something you can see in their work or results. If it still reads as \"teachers will attend\" or \"we will introduce\", that is an activity; move it into the plan and keep looking for the student change.",
         "Leaders who set and communicate clear learning goals for students had a moderate effect on student outcomes across the studies reviewed.", ["robinson2008"]),
    crit("c2", 3, "KPI", "Each KPI has a baseline, a target, a date and a data source.",
         "Put the KPIs in a four-column table (baseline, target, date, data source) and fill it at your next team meeting. A KPI with a blank cell stays off the plan until the cell is filled.",
         "Specific, hard goals lead to better performance than \"do your best\", which gives people no clear standard to aim at.", ["locke2002"]),
    crit("c3", 1, "KPI", "At least one leading KPI shows progress before the final result.",
         "Add one KPI you can check every two to four weeks, such as the share of visited lessons where students assess their work against criteria. Agree who collects it and on which dates.",
         "Goals only work when people get feedback that shows their progress toward them, so they can adjust effort or strategy in time.", ["locke2002"]),
    crit("c4", 2, "BI", "The team looked at the data and helped shape the goal before it was fixed.",
         "Before you fix the goal, give the team the baseline data in a 30-minute meeting and ask them to propose the target and the first KPI. Change your draft wherever their case is better than yours.",
         "In higher-performing schools, staff agreed on the school's goals more than in similar lower-performing schools.", ["robinson2008"], m=True),
    crit("c5", 2, "OW", "Every KPI has one named owner.",
         "Write one person's name next to each KPI, not a department or \"all staff\". Tell each owner this week and agree the date of their first check-in with you.",
         "People put in less effort on a group task when their own contribution can't be seen or evaluated; making it individual and identifiable reduces that drop.", ["karau1993"]),
    crit("c6", 2, "OW", "Staff can explain the goal and their own part in it in their own words.",
         "This week, ask three staff in passing: \"What are we aiming for this term, and what's your part?\" If two of the three can't answer, reword or retell the goal before anything else.",
         "Goal setting works when staff understand the goal and become committed to it, which goes beyond writing it into a plan.", ["robinson2008"]),
    crit("c7", 1, "M", "The goal is framed as a challenge worth taking on.",
         "When you present the goal, say why it is hard and what students gain if the team reaches it. Then ask the team what result would make them proud to report at the end of the year.",
         "Commitment to a hard goal rises when people see it as important, and leaders can build that with a vision worth working toward.", ["locke2002"], m=True),
]
T = [
    crit("t1", 3, "GA", "The gap was checked with evidence (visits, work samples, self-rating) before training was planned.",
         "Before you book any training, collect two kinds of evidence on the practice, for example short visits to five lessons and a quick staff self-rating. Write the gap in one sentence and plan only for that.",
         "Professional learning that improved student outcomes started by asking what students needed to learn, then what teachers needed to learn to meet those needs.", ["timperley2007"]),
    crit("t2", 2, "GA", "Training targets the gap, not what staff already do well.",
         "Hold the session plan against the gap sentence. Cut any part that covers what the visits showed staff already do, and give that time to practice on the gap.",
         "The same inquiry cycle builds teacher learning around the gap the student evidence shows, so time goes on what teachers need to learn next.", ["timperley2007"]),
    crit("t3", 2, "MC", "The practice was modeled, then practiced with feedback.",
         "Build the next session in three parts: a short model (live or on video), staff practicing with a colleague, and feedback against two or three look-fors. Keep talk about theory under ten minutes.",
         "Training that combines modeling, rehearsal and feedback with goal-setting and follow-up in school tended to have larger effects, though the difference is not yet certain.", ["sims2021"]),
    crit("t4", 2, "MC", "Follow-up coaching in classrooms is scheduled, not left open.",
         "Before the training day ends, put a coaching visit within two weeks in each teacher's calendar with the coach named. The visit looks only at the practice that was trained.",
         "Across 60 causal studies, coaching improved teachers' classroom practice and, by a smaller amount, student achievement.", ["kraft2018"]),
    crit("t5", 1, "EM", "Decisions and leadership of the work are handed over as capacity grows.",
         "Name one teacher who now uses the practice well and hand them one decision, such as the content of the next session or coaching two colleagues. Agree how they will report back to you.",
         "School leadership has more influence on schools and students when it is widely distributed.", ["leithwood2008"]),
    crit("t6", 2, "M", "Mistakes during practice are expected and discussed; coaching is about growth, not judgment.",
         "Keep coaching notes out of appraisal records and tell staff that you do. Start each coaching talk with what the teacher tried and what they would change, and share one of your own attempts that went wrong.",
         "Teams that feel safe to take interpersonal risks learn more, and a team leader's coaching helps build that safety.", ["edmondson1999"], m=True),
]
R = [
    crit("r1", 2, "TM", "Materials, tools and data access were ready before staff started.",
         "List what staff need on day one (templates, devices, logins, data reports) and check each item a week before launch. Delay the start rather than launch without them.",
         "Matching resources to the priority teaching goals had a measurable effect on student outcomes, smaller than goal setting or leading teacher learning.", ["robinson2008"]),
    crit("r2", 3, "PT", "Time for the work is on the timetable.",
         "Put the planning, meeting or coaching time into the timetable with a day, a period and a room. Time that exists only as \"when you can\" is the first to go.",
         "Extended time was needed in the programs that worked, but time alone was not enough; how it was used mattered more.", ["timperley2007"]),
    crit("r3", 2, "PT", "Something was removed to make room for the new work.",
         "Name one task, meeting or report you will stop or cut back for the staff involved, and announce it at the same time as the goal.",
         "People tend to look for something to add and miss the option of taking something away, unless they are prompted to consider it.", ["adams2021"]),
    crit("r4", 1, "OS", "Check-ins with KPI owners happen as scheduled.",
         "Set this term's check-in dates now, 15 minutes each, and protect them like a lesson. If one has to move, rebook it in the same week.",
         "Check-ins are where owners get the progress feedback that goals need in order to work.", ["locke2002"]),
    crit("r5", 2, "OS", "Barriers raised by KPI owners are acted on within a week.",
         "Keep a barrier log with three columns: barrier, who acts, by when. Get back to the owner on every item within a week, even when the answer is no.",
         "Small setbacks at work have a strong negative effect on motivation, so barriers left unanswered cost more than they seem to.", ["amabile2011"]),
    crit("r6", 1, "M", "Support is offered as investment in people, not as supervision.",
         "Open each check-in with \"What do you need from me?\" before you look at the data, and end it with one thing you will do for the owner.",
         "Lasting accountability comes from building staff capacity so they hold themselves and each other responsible, with outside checks in a supporting role.", ["fullan2015"], m=True),
]
M = [
    crit("m1", 2, "GM", "Targets stretch staff beyond their last result.",
         "Put each owner's target next to last year's result. If it is the same or lower, ask what one step higher would look like and agree it together.",
         "Harder specific goals produced more effort and better performance, until people reached the limits of their ability.", ["locke2002"]),
    crit("m2", 2, "GM", "Setbacks are discussed openly, without blame.",
         "Add a standing item to team meetings, \"What didn't work and what we learned\", and go first with an example of your own.",
         "Teams that can discuss mistakes without fear show more learning behavior, and that learning behavior predicts team performance.", ["edmondson1999"]),
    crit("m3", 1, "GM", "Praise goes to strategy and persistence, not talent.",
         "When you praise someone this week, name what they did (\"You re-planned the unit after the first quiz\") and drop lines like \"You're a natural\".",
         "Children praised for intelligence came to care more about looking smart and did worse after a setback than children praised for effort.", ["mueller1998"]),
    crit("m4", 2, "IM", "Staff have a real say in how the goal is reached.",
         "Hold the goal and the KPI fixed, then let each owner choose the method and the first step. Ask for their plan instead of handing them yours.",
         "People are more self-motivated when their need for autonomy is supported, along with their needs for competence and connection.", ["deci2000"]),
    crit("m5", 1, "IM", "Staff can see their own progress and its effect on students.",
         "Send each owner the leading KPI data on the day it is collected, with one piece of student work that shows the change.",
         "Making progress in meaningful work was the event most often linked to people's best days at work, and even small wins counted.", ["amabile2011"]),
    crit("m6", 1, "RC", "Progress is recognized specifically: the person, the practice, the effect.",
         "Once a fortnight, recognize one person in a staff meeting or a short note in three parts: who, what they did, and what changed for students.",
         "Across 128 experiments, positive feedback raised people's interest in a task, while tangible rewards often lowered it.", ["deci1999"]),
]

sections = [
    {"id": "CL", "letter": "C", "name": en("Clarity"),
     "question": en("Does everyone know what we're aiming for, how we'll measure it, and who owns each part?"),
     "overview": {"kicker": en("Stage 1 · the what"), "points": [
        en("IG · Impact goal: a change for students, not an activity for staff"),
        en("KPI · Baseline, target, date and data source; at least one leading KPI"),
        en("BI · Buy-in: the team shapes the goal before it is fixed"),
        en("OW · Ownership: one named owner per KPI")]},
     "readings": readings(
        "Nobody can yet say what the team is aiming for or how it will be measured. Rewrite the goal as a change for students first.",
        "There is a goal, but the KPIs, owners or buy-in are missing. Fill the KPI table before anything else.",
        "The goal is mostly clear. Close the last gaps so every owner can explain it in their own words.",
        "The goal is clear, measured and owned. Staff can explain it and their part in it."),
     "criteria": C},
    {"id": "TR", "letter": "T", "name": en("Training"),
     "question": en("Can they do what the goal needs?"),
     "overview": {"kicker": en("Stage 2 · capacity"), "points": [
        en("GA · Gap analysis: find the real gap with evidence; train only for it"),
        en("MC · Model and coach: show it, practice with feedback, coach in classrooms"),
        en("EM · Empower: hand over decisions as capacity grows")]},
     "readings": readings(
        "Training isn't based on evidence of a gap yet. Visit five lessons before you plan any session.",
        "Some training happens, but it isn't aimed at the real gap or followed into classrooms. Put coaching visits in the calendar.",
        "Training mostly builds the practice. Close the gaps so staff use it without being prompted.",
        "Staff are trained for the real gap, coached in class and trusted with decisions."),
     "criteria": T},
    {"id": "RS", "letter": "R", "name": en("Resources"),
     "question": en("Do they have what the task needs, including time?"),
     "overview": {"kicker": en("Stage 3 · support"), "points": [
        en("TM · Tools and materials ready before work starts"),
        en("PT · Protected time on the timetable, with something removed to make room"),
        en("OS · Ongoing support: check-ins and quick action on barriers")]},
     "readings": readings(
        "Staff are being asked to do the work without the time or tools for it. Put the time on the timetable first.",
        "Some support is there, but \"no time\" or \"no materials\" will still be the reason things slip. Remove one task to make room.",
        "Resources mostly hold. Close the gaps so check-ins and barriers get answered every time.",
        "Time, tools and support are in place, and nobody can blame the system when something slips."),
     "criteria": R},
    {"id": "MM", "letter": "M", "name": en("Mindset and motivation"),
     "question": en("Do they want to, and do they believe they can improve?"),
     "overview": {"kicker": en("Stage 4 · drive"), "tag": en("Most important"), "key": True, "points": [
        en("GM · Growth mindset: stretch targets, setbacks discussed openly, praise for strategy"),
        en("IM · Intrinsic motivators: autonomy, mastery, purpose"),
        en("RC · Recognition: the person, the practice, the effect")]},
     "readings": readings(
        "Staff are doing the work, if at all, because they were told to. Start with setbacks: talk about one of your own at the next meeting.",
        "Some drive is there, but targets are safe or setbacks go unspoken. Stretch one target with its owner.",
        "Staff mostly want this and believe they can do it. Give them more say in how, and show them their progress.",
        "Staff choose harder targets, talk openly about setbacks and can see the difference they make."),
     "criteria": M},
]

def band(mn, name, desc):
    return {"min": mn, "name": en(name), "desc": en(desc)}

refs = [
    ("adams2021", "Adams et al., 2021", "Adams, G. S., Converse, B. A., Hales, A. H., & Klotz, L. E. (2021). People systematically overlook subtractive changes. *Nature, 592*(7853), 258–261. https://doi.org/10.1038/s41586-021-03380-y"),
    ("amabile2011", "Amabile & Kramer, 2011", "Amabile, T. M., & Kramer, S. J. (2011). The power of small wins. *Harvard Business Review, 89*(5). https://hbr.org/2011/05/the-power-of-small-wins"),
    ("deci1999", "Deci et al., 1999", "Deci, E. L., Koestner, R., & Ryan, R. M. (1999). A meta-analytic review of experiments examining the effects of extrinsic rewards on intrinsic motivation. *Psychological Bulletin, 125*(6), 627–668. https://doi.org/10.1037/0033-2909.125.6.627"),
    ("deci2000", "Deci & Ryan, 2000", "Deci, E. L., & Ryan, R. M. (2000). The \"what\" and \"why\" of goal pursuits: Human needs and the self-determination of behavior. *Psychological Inquiry, 11*(4), 227–268. https://doi.org/10.1207/S15327965PLI1104_01"),
    ("dweck2006", "Dweck, 2006", "Dweck, C. S. (2006). *Mindset: The new psychology of success*. Random House."),
    ("edmondson1999", "Edmondson, 1999", "Edmondson, A. (1999). Psychological safety and learning behavior in work teams. *Administrative Science Quarterly, 44*(2), 350–383. https://doi.org/10.2307/2666999"),
    ("fullan2015", "Fullan et al., 2015", "Fullan, M., Rincón-Gallardo, S., & Hargreaves, A. (2015). Professional capital as accountability. *Education Policy Analysis Archives, 23*(15). https://doi.org/10.14507/epaa.v23.1998"),
    ("gilbert1978", "Gilbert, 1978", "Gilbert, T. F. (1978). *Human competence: Engineering worthy performance*. McGraw-Hill."),
    ("karau1993", "Karau & Williams, 1993", "Karau, S. J., & Williams, K. D. (1993). Social loafing: A meta-analytic review and theoretical integration. *Journal of Personality and Social Psychology, 65*(4), 681–706. https://doi.org/10.1037/0022-3514.65.4.681"),
    ("kraft2018", "Kraft et al., 2018", "Kraft, M. A., Blazar, D., & Hogan, D. (2018). The effect of teacher coaching on instruction and achievement: A meta-analysis of the causal evidence. *Review of Educational Research, 88*(4), 547–588. https://doi.org/10.3102/0034654318759268"),
    ("leithwood2008", "Leithwood et al., 2008", "Leithwood, K., Harris, A., & Hopkins, D. (2008). Seven strong claims about successful school leadership. *School Leadership & Management, 28*(1), 27–42. https://doi.org/10.1080/13632430701800060"),
    ("locke2002", "Locke & Latham, 2002", "Locke, E. A., & Latham, G. P. (2002). Building a practically useful theory of goal setting and task motivation: A 35-year odyssey. *American Psychologist, 57*(9), 705–717. https://doi.org/10.1037/0003-066X.57.9.705"),
    ("mager1997", "Mager & Pipe, 1997", "Mager, R. F., & Pipe, P. (1997). *Analyzing performance problems: Or, you really oughta wanna* (3rd ed.). CEP Press."),
    ("mueller1998", "Mueller & Dweck, 1998", "Mueller, C. M., & Dweck, C. S. (1998). Praise for intelligence can undermine children's motivation and performance. *Journal of Personality and Social Psychology, 75*(1), 33–52. https://doi.org/10.1037/0022-3514.75.1.33"),
    ("robinson2008", "Robinson et al., 2008", "Robinson, V. M. J., Lloyd, C. A., & Rowe, K. J. (2008). The impact of leadership on student outcomes: An analysis of the differential effects of leadership types. *Educational Administration Quarterly, 44*(5), 635–674. https://doi.org/10.1177/0013161X08321509"),
    ("sims2021", "Sims et al., 2021", "Sims, S., Fletcher-Wood, H., O'Mara-Eves, A., Cottingham, S., Stansfield, C., Van Herwegen, J., & Anders, J. (2021). *What are the characteristics of effective teacher professional development? A systematic review and meta-analysis*. Education Endowment Foundation. https://educationendowmentfoundation.org.uk/education-evidence/evidence-reviews/teacher-professional-development-characteristics"),
    ("timperley2007", "Timperley et al., 2007", "Timperley, H., Wilson, A., Barrar, H., & Fung, I. (2007). *Teacher professional learning and development: Best evidence synthesis iteration*. Ministry of Education. https://www.educationcounts.govt.nz/publications/series/2515/15341"),
]

base = pathlib.Path(__file__).resolve().parent.parent
quadlens = json.loads((base / "quadlens" / "quadlens.data.json").read_text(encoding="utf-8"))

data = {
    "meta": {"id": "leadctrm", "name": en("LeadCTRM"), "lang": "en", "dir": "ltr", "dataVersion": "1.0.0",
             "pageTitle": en("LeadCTRM | Dr. A. Sattar Amri"),
             "ogTitle": en("LeadCTRM: from a clear goal to a team that owns it"),
             "pageDescription": en("LeadCTRM is a checklist for school leaders: twenty-five look-fors across Clarity, Training, Resources and Mindset and motivation. Tick what is in place and see where your initiative needs work first.")},
    "links": quadlens["links"],
    "hero": {"brandline": en("LeadCTRM"), "byline": en("· by Dr. A. Sattar Amri"),
             "headline": en("From a clear goal to a team that {owns} it."),
             "lead": en("A four-stage framework for school leaders who need a team to reach a goal and keep reaching it: make the goal clear, build the capacity, provide the resources, and grow the mindset that keeps people going when the work gets hard."),
             "lettersLabel": en("The four stages"),
             "pdf": "leadctrm-checklist.pdf"},
    "overview": [
        {"type": "cards", "title": en("The four stages"),
         "intro": en("Each stage asks one question about the team. An initiative works when the answer to all four is yes.")},
        {"type": "flow", "title": en("Two orders, one framework"),
         "intro": en("Use one order to build an initiative and another to fix one that is stalling."),
         "blockTitle": en("Building a new initiative"),
         "ariaLabel": en("Clarity, then Training, then Resources, then Mindset and motivation"),
         "steps": ["C", "T", "R", "M"],
         "body": en("Make the goal clear, build capacity, put the support in place, then work deliberately on mindset and motivation.")},
        {"type": "note", "title": en("Diagnosing one that is stalling"),
         "blockTitle": en("Check C, then R, then T, then M"),
         "body": en("Clarity is the most common gap and the cheapest to fix. Check Resources before Training. Look at mindset last, so people aren't blamed for problems the system created. Your results follow the same logic: foundation gaps in Clarity, Training and Resources come up before mindset.")},
        {"type": "table", "title": en("M is also a layer across C, T and R"),
         "intro": en("Mindset is stage 4, and it also runs through the first three stages. Your results show both."),
         "blockTitle": en("Mindset inside each stage"),
         "rows": [
            {"label": en("In Clarity"), "text": en("The goal is framed as a challenge worth taking on, and the team helps set it.")},
            {"label": en("In Training"), "text": en("Mistakes during practice are expected and discussed; coaching is about growth, not judgment.")},
            {"label": en("In Resources"), "text": en("Support is offered as investment in people, not as supervision.")}]},
    ],
    "checklist": {"title": en("The LeadCTRM checklist"),
                  "intro": en("Twenty-five look-fors across the four stages. Tick what is true for one initiative, then press Show my results. Use it to plan an initiative, review one that is stalling, or reflect afterwards."),
                  "pdfLink": en("Prefer paper? Download the printable checklist."),
                  "panelTitle": en("Your initiative so far")},
    "sections": sections,
    "bands": [
        band(0, "Not yet set up to succeed", "The goal, the skills or the support the team needs are mostly missing."),
        band(40, "Partly set up", "Some stages hold; others leave the team unclear, untrained or short of time."),
        band(65, "Set up for most of the team", "Secure, with a few gaps that will slow some owners down."),
        band(85, "A team that owns the goal", "Clear, trained, resourced and motivated: the team can reach the goal and keep reaching it."),
    ],
    "bandCap": {"sectionBelow": 40, "maxBand": 2},
    "priorities": {"count": 3, "freeMinWeight": 2, "tasteMinWeight": 3, "tasteShowFixes": 1},
    "nextLevel": en("All twenty-five look-fors are in place. Next challenge: hand the framework over. Ask one KPI owner to run LeadCTRM on their own part of the work with their team, and review their results with them in a month."),
    "related": {"title": en("Related work"),
        "paragraphs": [
            en("LeadCTRM is my framework for leading a team to a goal it owns. It builds on Gilbert (1978) and Mager and Pipe (1997) on finding the real cause of a performance gap, Locke and Latham (2002) on goal setting, Deci and Ryan (2000) on intrinsic motivation, and Dweck (2006) on growth mindset."),
            en("What LeadCTRM adds is the four stages in two orders (one to build, one to diagnose), mindset as both a stage and a layer across the other three, and twenty-five look-fors with a priority order that tells a leader which gap to close first.")],
        "limitation": en("Much of the motivation and goal research comes from workplaces or laboratories (Locke and Latham; Karau and Williams; Deci and colleagues; Adams and colleagues; Amabile and Kramer; Edmondson), and the fixes apply it to school teams. Mueller and Dweck (1998), like much mindset research, studied children. Sims and colleagues (2021) found larger effects for training with all four elements, but the difference was not statistically significant. Leithwood and colleagues (2008) call the evidence for distributed leadership less direct than for their other claims. Robinson and colleagues (2008) base some effect sizes on few studies. Timperley and colleagues (2007) found that time on its own did not raise outcomes, so protected time has to be used well.")},
    "references": [{"id": i, "short": s, "apa": en(a)} for i, s, a in refs],
    "about": quadlens["about"],
    "contact": {"title": en("Bring LeadCTRM to your school"),
                "body": en("Workshops for senior and middle leaders, coaching on one live initiative, and support to set goals your teams measure and own."),
                "whatsapp": "97339414182", "phoneDisplay": "+973 3941 4182", "email": "a.sattar73@gmail.com"},
    "pdf": {"title": en("The LeadCTRM checklist"),
            "subtitle": en("Use it to plan an initiative, review one that is stalling, or reflect afterwards."),
            "lessonLine": en("Initiative / goal / leader / date:"),
            "tickHint": en("Tick what is in place. Leave a box blank if you can't show the evidence."),
            "reflectTitle": en("What to do next"),
            "reflectQs": [en("First gap (check in the order C, R, T, M):"), en("Next action, owner and date:")],
            "onlineLine": en("Get your top priority online: asattar73-mnm.github.io/leadctrm"),
            "credit": en("LeadCTRM framework by Dr. A. Sattar Amri · Teacher's Lighthouse · YouTube @TeachersLighthouseTV · a.sattar73@gmail.com · WhatsApp +973 3941 4182"),
            "rights": en("© Dr. A. Sattar Amri | All Rights Reserved. Free to use in your own school; not for resale.")},
    "labels": {},
    "extensions": {"layers": [{
        "id": "mlayer", "tag": "m", "name": en("Mindset across C, T and R"), "capBelow": 40,
        "capName": en("Mindset across C, T and R"),
        "readings": readings(
            "The first three stages run without any attention to mindset. Start in Clarity: let the team help set the goal.",
            "Mindset shows up in one stage but not the others. Check that coaching feels like growth, not judgment.",
            "Mindset runs through most of the system. Close the last gap so support feels like investment, not supervision.",
            "Mindset is built into the goal, the training and the support, not left to stage 4.")}]},
}

out = pathlib.Path(__file__).resolve().parent / "leadctrm.data.json"
out.write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
print("wrote", out)
