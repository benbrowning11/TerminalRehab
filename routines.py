"""
Routine definitions.
To add a new day type: add a new dict to ROUTINES with the same shape.
Order in ROUTINES controls display order.
"""

ROUTINES = {
    "climbing": {
        "label": "Climbing Day",
        "subtitle": "Pre-session prehab — before warming up on the wall",
        "icon": "⛰",
        "color": "#c4895a",
        "sections": [
            {
                "title": "Wrist & Forearm Prehab",
                "time": "5 min",
                "exercises": [
                    {"name": "Wrist Circles", "detail": "10 each direction, each wrist. Slow, full range.", "sets": None, "why": "Warms synovial fluid and primes the dorsal wrist before loading."},
                    {"name": "Prayer Stretch & Reverse", "detail": "Hold 20s each. Gentle pressure through forearm.", "sets": "2×20s", "why": "Lengthens flexors and extensors. The reverse decompresses dorsal structures jammed during slopers."},
                    {"name": "Tabletop Wrist Loading", "detail": "Hands & knees, fingers forward — rock weight forward. Then fingers toward knees.", "sets": "2×20s", "why": "Gradually loads the wrist in extension under controlled bodyweight. Builds joint tolerance."},
                    {"name": "Finger Extensor Band Work", "detail": "Rubber band around fingertips, open hand against resistance.", "sets": "3×15/hand", "why": "Restores flexor/extensor balance. Climbing overdevelops flexors, pulling wrist tendons unevenly."},
                    {"name": "Eccentric Wrist Curls", "detail": "Dumbbell, forearm on knee. Curl up with both hands, lower slowly with one. Palm up then down.", "sets": "2×10/side", "why": "Gold standard for tendon rehab. Palm-down targets your extensor problem area."},
                    {"name": "Dorsal Wrist Mobilisation", "detail": "Back of hand flat on table, fingers toward you, press down gently.", "sets": "3×20s", "why": "Opens the dorsal space that gets compressed during slopers and crimps."},
                ],
            },
            {
                "title": "Shoulder Stability",
                "time": "5 min",
                "exercises": [
                    {"name": "Wall Slides", "detail": "Back flat on wall, arms in goalpost. Slide up overhead keeping wall contact.", "sets": "2×10", "why": "Trains scapular control overhead — directly relevant to your left impingement history."},
                    {"name": "Prone Y-T-W Raises", "detail": "Face down, raise arms into Y, T, then W. Thumbs up, hold 3s.", "sets": "2×6/letter", "why": "Each letter targets different rotator cuff and scapular stabilisers. Rebuilds left shoulder stability."},
                    {"name": "Side-Lying External Rotation", "detail": "Left side focus. Lie on right, left elbow at ribs, rotate forearm to ceiling.", "sets": "2×12", "why": "The single most important exercise for your shoulder. Isolates the muscles preventing the humeral head from sliding forward."},
                    {"name": "Light Dead Hang", "detail": "Hangboard, both hands, feet on ground (<70% weight). Shoulder blades down and back.", "sets": "3×15-20s", "why": "Decompresses the shoulder under gentle traction. Focus on scapular engagement."},
                ],
            },
        ],
    },
    "rest": {
        "label": "Rest Day",
        "subtitle": "Full routine — prehab, flexibility, splits, and strength",
        "icon": "🔄",
        "color": "#5a8ec4",
        "sections": [
            {
                "title": "Wrist & Forearm Prehab",
                "time": "5 min",
                "exercises": [
                    {"name": "Wrist Circles", "detail": "10 each direction, each wrist. Slow, full range.", "sets": None, "why": "Maintains joint mobility between climbing sessions."},
                    {"name": "Prayer Stretch & Reverse", "detail": "Hold 20s each. Gentle pressure through forearm.", "sets": "2×20s", "why": "Recovery — lengthens forearm muscles and reduces residual tension."},
                    {"name": "Tabletop Wrist Loading", "detail": "Hands & knees, rock forward over wrists. Then fingers toward knees.", "sets": "2×20s", "why": "Rest days are where real wrist adaptation happens. This controlled loading drives it."},
                    {"name": "Finger Extensor Band Work", "detail": "Rubber band around fingertips, open hand against resistance.", "sets": "3×15/hand", "why": "Daily flexor/extensor rebalancing. These muscles recover fast, so daily work builds endurance."},
                    {"name": "Eccentric Wrist Curls", "detail": "Dumbbell, forearm on knee. Curl up with both hands, lower slowly with one.", "sets": "2×10/side", "why": "Tendon remodels during recovery. Regular eccentric stimulus drives that remodelling correctly."},
                    {"name": "Dorsal Wrist Mobilisation", "detail": "Back of hand on table, fingers toward you, press down gently.", "sets": "3×20s", "why": "Consistent small doses prevent the joint capsule tightening between sessions."},
                    {"name": "Wrist Rotations Under Load", "detail": "Hold dumbbell, arm out front, slow full circles.", "sets": "10/dir/wrist", "why": "Strengthens small stabilisers (pronators, supinators) that keep the wrist tracking on slopers."},
                ],
            },
            {
                "title": "Shoulder Stability",
                "time": "5 min",
                "exercises": [
                    {"name": "Wall Slides", "detail": "Back flat on wall, arms in goalpost. Slide up overhead.", "sets": "2×10", "why": "Rest-day scapular control. If you lose wall contact, that's the edge of your range."},
                    {"name": "Prone Y-T-W Raises", "detail": "Face down. Y, T, W shapes. Thumbs up, 3s hold.", "sets": "2×6/letter", "why": "Accumulates the reps needed to match left shoulder stabiliser strength to right."},
                    {"name": "Side-Lying External Rotation", "detail": "Left side focus. Elbow tucked, rotate forearm to ceiling.", "sets": "2×12", "why": "Daily frequency matters more than intensity for the infraspinatus."},
                    {"name": "Light Dead Hang", "detail": "Hangboard, feet on ground. Shoulders engaged, not shrugging.", "sets": "3×15-20s", "why": "Also serves as gentle finger/forearm maintenance between climbing sessions."},
                ],
            },
            {
                "title": "Climbing Flexibility",
                "time": "10 min",
                "exercises": [
                    {"name": "Deep Squat Hold", "detail": "Feet wider than shoulders, toes out, sink deep. Door frame for balance.", "sets": "60s hold", "why": "Opens hips, ankles, and lower back simultaneously. High feet and hips-to-wall on steep terrain."},
                    {"name": "Pigeon Pose", "detail": "Each side, 60s. Ease into it.", "sets": "60s/side", "why": "Deep hip rotators for flagging. Limited rotation forces compensation through your lower back and shoulders."},
                    {"name": "Frog Stretch", "detail": "Hands & knees, knees wide, feet out, sink hips to floor.", "sets": "60s hold", "why": "Hip abduction for stemming, rock-overs, and mantles. Keeps centre of gravity close to wall."},
                    {"name": "Thoracic Rotation", "detail": "Hand behind head, rotate elbow to ceiling. Hold 2s at top.", "sets": "10/side", "why": "Stiff thoracic spine forces the shoulder to compensate — direct impingement contributor."},
                    {"name": "Lat & Shoulder Stretch", "detail": "Kneel, hands on wall overhead, sink chest down.", "sets": "30s hold", "why": "Tight lats are one of the most common causes of shoulder impingement in climbers."},
                    {"name": "Ankle Mobilisation", "detail": "Foot on wall, drive knee forward over toes.", "sets": "30s/side", "why": "Ankle dorsiflexion = better footwork on slabs. Less arm/wrist load."},
                ],
            },
            {
                "title": "Splits Progression",
                "time": "8 min",
                "exercises": [
                    {"name": "Kneeling Hip Flexor Stretch", "detail": "Rear knee down, front foot flat. Tuck pelvis under, lean forward gently.", "sets": "45s/side", "why": "Tight hip flexors are the #1 limiter for front splits and high steps on the wall."},
                    {"name": "Half Splits (Runner's Stretch)", "detail": "From kneeling lunge, shift hips back, straighten front leg. Fold forward with flat back.", "sets": "45s/side", "why": "Hamstring flexibility in a position that transfers directly to front splits."},
                    {"name": "Front Split Progression", "detail": "Slide into deepest comfortable front split. Support through hands. Hold at end range.", "sets": "60s/side", "why": "Progressive overload for flexibility — time under stretch at true end range. High feet and heel hooks at head height."},
                    {"name": "Pancake Stretch", "detail": "Seated, legs wide in V. Hinge forward from hips with flat back.", "sets": "60s hold", "why": "Adductors and hamstrings together — the two groups limiting middle splits."},
                    {"name": "Middle Split Progression", "detail": "Standing or against wall, slide feet wide. Hands on floor for support. Hold at end range.", "sets": "60s hold", "why": "Maps directly to wide stemming and straddle positions."},
                ],
            },
            {
                "title": "General Strength",
                "time": "10 min — 3× per week",
                "exercises": [
                    {"name": "Push-Ups", "detail": "Full range, core locked. Slow eccentric to 3s if too easy.", "sets": "3×8-12", "why": "Balances pulling dominance. Also trains serratus anterior — critical for your left shoulder."},
                    {"name": "Split Squats", "detail": "Each leg. Keep upright, control the descent.", "sets": "3×10/leg", "why": "Strong legs mean less arm reliance. Single-leg builds ankle and knee stability."},
                    {"name": "Dead Bugs", "detail": "Back pressed to floor, extend opposite arm and leg slowly.", "sets": "3×8/side", "why": "Deep core stability. Without it, force leaks through your torso to shoulders and wrists."},
                    {"name": "Dumbbell Bent-Over Rows", "detail": "Hinge at hips, flat back. Row dumbbell to hip, squeeze shoulder blade.", "sets": "3×12/arm", "why": "Mid-back and posterior shoulder strength. Single-arm addresses left/right imbalance."},
                    {"name": "Plank", "detail": "Active tension — squeeze everything. Not passive holding.", "sets": "2×30-45s", "why": "Core as a rigid unit — exactly how it works during climbing."},
                ],
            },
        ],
    },
    "easy": {
        "label": "Easy / Recovery Day",
        "subtitle": "Prehab and flexibility only — no strength",
        "icon": "🌿",
        "color": "#6abf8a",
        "sections": [
            {
                "title": "Wrist & Forearm Prehab",
                "time": "5 min",
                "exercises": [
                    {"name": "Wrist Circles", "detail": "10 each direction, each wrist.", "sets": None, "why": "Gentle daily maintenance to prevent stiffness."},
                    {"name": "Prayer Stretch & Reverse", "detail": "Hold 20s each.", "sets": "2×20s", "why": "Light stretching to keep forearm tissue pliable without adding training stress."},
                    {"name": "Tabletop Wrist Loading", "detail": "Rock forward over wrists, both directions.", "sets": "2×20s", "why": "Even the gentle version maintains wrist extension tolerance."},
                    {"name": "Dorsal Wrist Mobilisation", "detail": "Back of hand on table, press down gently.", "sets": "3×20s", "why": "Stretch, not strengthening — appropriate for recovery days."},
                ],
            },
            {
                "title": "Shoulder Stability",
                "time": "5 min",
                "exercises": [
                    {"name": "Wall Slides", "detail": "Back on wall, slide arms up and down.", "sets": "2×10", "why": "Motor control, not strength. Reinforces good patterns without fatigue."},
                    {"name": "Prone Y-T-W Raises", "detail": "Face down. Y, T, W. Thumbs up.", "sets": "2×6/letter", "why": "Light enough for daily use. Frequency builds the neuromuscular connection."},
                    {"name": "Side-Lying External Rotation", "detail": "Left side focus.", "sets": "2×12", "why": "Most important daily habit for your left shoulder."},
                ],
            },
            {
                "title": "Climbing Flexibility",
                "time": "10 min",
                "exercises": [
                    {"name": "Deep Squat Hold", "detail": "Feet wide, sink deep.", "sets": "60s hold", "why": "Flexibility is built through frequency. Muscles relax deeper on easy days."},
                    {"name": "Pigeon Pose", "detail": "Each side, ease into it.", "sets": "60s/side", "why": "Muscles are less guarded on recovery days — take advantage for range gains."},
                    {"name": "Frog Stretch", "detail": "Knees wide, sink hips.", "sets": "60s hold", "why": "One of the highest-return flexibility exercises for climbing."},
                    {"name": "Thoracic Rotation", "detail": "Hand behind head, rotate to ceiling.", "sets": "10/side", "why": "Prevents thoracic stiffness that feeds into shoulder problems."},
                    {"name": "Lat & Shoulder Stretch", "detail": "Kneel, hands on wall overhead, sink chest.", "sets": "30s hold", "why": "Keeps lats from undoing your shoulder stability work."},
                ],
            },
            {
                "title": "Splits Progression (Light)",
                "time": "5 min",
                "exercises": [
                    {"name": "Kneeling Hip Flexor Stretch", "detail": "Rear knee down, front foot flat. Tuck pelvis, lean forward.", "sets": "45s/side", "why": "Recovery days are ideal — gentle, frequent stretching makes more progress than intense sessions."},
                    {"name": "Half Splits (Runner's Stretch)", "detail": "Shift hips back, straighten front leg. Fold forward with flat back.", "sets": "45s/side", "why": "Hamstrings are less guarded on easy days — deeper range is available."},
                    {"name": "Pancake Stretch", "detail": "Seated, legs wide. Hinge forward from hips with flat back.", "sets": "60s hold", "why": "Gentle adductor and hamstring work supporting middle split progression."},
                ],
            },
        ],
    },
}

WEEKLY_SCHEDULE = [
    {"day": "Monday",    "type": "rest",     "note": "Full routine — strength + splits"},
    {"day": "Tuesday",   "type": "easy",     "note": "Recovery — flex + splits"},
    {"day": "Wednesday", "type": "climbing", "note": "Prehab → climb"},
    {"day": "Thursday",  "type": "rest",     "note": "Full routine — strength + splits"},
    {"day": "Friday",    "type": "easy",     "note": "Recovery — flex + splits"},
    {"day": "Saturday",  "type": "climbing", "note": "Prehab → climb (skip if 1 session/wk)"},
    {"day": "Sunday",    "type": None,       "note": "Full rest — nothing"},
]

DAY_ORDER = list(ROUTINES.keys())
