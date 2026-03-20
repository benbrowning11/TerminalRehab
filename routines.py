"""
Routine definitions for TerminalRehab.

5 active day types: climbing, training_a, training_b, flex, recovery
CYCLE defines the rolling schedule — climbing inserts without advancing it.
Sections with bonus=True are optional; core (bonus=False) sections are required.
"""

ROUTINES = {
    "climbing": {
        "label": "Climbing Day",
        "subtitle": "Pre-session prehab — do this before warming up on the wall",
        "icon": "⛰",
        "color": "#c4895a",
        "sections": [
            {
                "title": "Wrist & Forearm",
                "time": "5 min",
                "bonus": False,
                "exercises": [
                    {
                        "name": "Wrist Circles",
                        "detail": "10 each direction, each wrist. Slow, full range.",
                        "sets": None,
                        "why": "Warms synovial fluid in the wrist joint and primes the dorsal structures before any loading. Non-negotiable before climbing.",
                    },
                    {
                        "name": "Prayer Stretch & Reverse",
                        "detail": "Palms together, push down. Then backs of hands together, push down. 20s each.",
                        "sets": "2×20s",
                        "why": "Lengthens flexors (prayer) and extensors (reverse). The reverse decompresses the dorsal wrist that takes stress on slopers — your specific problem area.",
                    },
                    {
                        "name": "Finger Extensor Band",
                        "detail": "Rubber band around all fingertips, spread fingers against resistance. Full open.",
                        "sets": "3×15/hand",
                        "why": "Climbing massively overdevelops the finger flexors. This restores balance and reduces the uneven pull on your dorsal wrist tendons.",
                    },
                    {
                        "name": "Dorsal Wrist Mobilisation",
                        "detail": "Back of hand flat on table, fingers toward you. Gently press hand down and lean forward over it.",
                        "sets": "3×20s",
                        "why": "Opens the dorsal wrist capsule that gets compressed during slopers and crimps. Directly targets your pain location.",
                    },
                ],
            },
            {
                "title": "Shoulder Stability",
                "time": "5 min",
                "bonus": False,
                "exercises": [
                    {
                        "name": "Wall Slides",
                        "detail": "Back flat on wall, arms in goalpost. Slide up overhead keeping all contact. If the arm lifts off — that's your actual range.",
                        "sets": "2×10",
                        "why": "Trains scapular upward rotation under control. Directly relevant to your left impingement — this builds the serratus and lower trap that are likely weak.",
                    },
                    {
                        "name": "Side-Lying External Rotation",
                        "detail": "Lie on right side. Left elbow glued to ribs at 90°. Rotate forearm up toward ceiling. Lower slowly over 3s.",
                        "sets": "2×12",
                        "why": "The single most important exercise for your shoulder. Strengthens infraspinatus — the muscle preventing the humeral head from sliding forward into the impingement zone.",
                    },
                    {
                        "name": "Prone Y-T-W",
                        "detail": "Face down. Raise arms into Y shape, then T, then W (thumbs up). Hold 2s at top of each letter.",
                        "sets": "2×6 each letter",
                        "why": "Y = lower trap, T = mid trap and rhomboids, W = infraspinatus and teres minor. Together they rebuild the full scapular stabiliser chain.",
                    },
                ],
            },
            {
                "title": "Quick Mobility",
                "time": "2 min",
                "bonus": False,
                "exercises": [
                    {
                        "name": "Deep Squat Hold",
                        "detail": "Feet shoulder-width, toes out. Sink deep. Use doorframe for balance if needed. Elbows push knees out.",
                        "sets": "45s",
                        "why": "Opens hips and ankles before climbing. Better hip mobility means higher feet, which means less arm load.",
                    },
                    {
                        "name": "Thoracic Rotation",
                        "detail": "Seated or kneeling, hand behind head. Rotate elbow up toward the ceiling. Hold 1s at top.",
                        "sets": "10/side",
                        "why": "A stiff thoracic spine forces the shoulder to compensate during overhead moves — one of the main drivers of your impingement.",
                    },
                ],
            },
        ],
    },

    "training_a": {
        "label": "Training A — Upper",
        "subtitle": "Shoulder stability, wrist prehab, push/pull balance",
        "icon": "💪",
        "color": "#5a8ec4",
        "sections": [
            {
                "title": "Wrist & Forearm",
                "time": "6 min",
                "bonus": False,
                "exercises": [
                    {
                        "name": "Wrist Circles",
                        "detail": "10 each direction, each wrist. Slow, full range.",
                        "sets": None,
                        "why": "Daily joint prep. Synovial fluid distribution is the first line of wrist health — especially with heavy keyboard use.",
                    },
                    {
                        "name": "Prayer Stretch & Reverse",
                        "detail": "Palms together push down, then backs of hands together push down. 20s each.",
                        "sets": "2×20s",
                        "why": "Rest days are where tissue adaptation happens — this controlled stretch drives lengthening of both flexors and extensors.",
                    },
                    {
                        "name": "Eccentric Wrist Curls",
                        "detail": "Forearm on knee, 2kg. Curl up with two hands, lower with one over 3s. Palm up (flexors) then palm down (extensors).",
                        "sets": "2×10/side each way",
                        "why": "Gold standard for tendon remodelling. The palm-down set directly targets your dorsal wrist extensors — the ones aggravated by slopers and typing.",
                    },
                    {
                        "name": "Finger Extensor Band",
                        "detail": "Rubber band around fingertips, spread fingers against resistance.",
                        "sets": "3×15/hand",
                        "why": "These muscles recover fast — daily frequency builds endurance in the flexor/extensor balance that protects your wrist.",
                    },
                    {
                        "name": "Dorsal Wrist Mobilisation",
                        "detail": "Back of hand on table, press down and lean. Also try with fingers pointing sideways for a different angle.",
                        "sets": "3×20s",
                        "why": "Consistent small doses prevent the joint capsule tightening — especially important given your keyboard workload.",
                    },
                ],
            },
            {
                "title": "Shoulder Stability",
                "time": "6 min",
                "bonus": False,
                "exercises": [
                    {
                        "name": "Wall Slides",
                        "detail": "Back on wall, goalpost arms. Slide overhead and back down. Every part stays touching the wall.",
                        "sets": "2×10",
                        "why": "Non-negotiable for your impingement. Builds serratus anterior and lower trap — the muscles your impingement has likely weakened.",
                    },
                    {
                        "name": "Prone Y-T-W",
                        "detail": "Face down, Y then T then W. Thumbs up throughout. 2s hold at top each rep.",
                        "sets": "2×6 each letter",
                        "why": "Twice-weekly frequency accumulates the volume to rebuild the scapular stabilisers properly. This is a maintenance dose — enough to drive adaptation.",
                    },
                    {
                        "name": "Side-Lying External Rotation",
                        "detail": "Left side focus. Elbow at 90° glued to ribs. Rotate forearm up. Lower in 3s. Add a 2kg weight if pain-free.",
                        "sets": "3×12",
                        "why": "Three sets today (Training A is your main upper day). Infraspinatus strength is what keeps the shoulder centred under load.",
                    },
                    {
                        "name": "Light Dead Hang",
                        "detail": "Doorframe or hangboard. Both hands, feet lightly on floor (50-60% bodyweight). Shoulder blades actively down and back — not passive.",
                        "sets": "3×20s",
                        "why": "Decompresses the shoulder joint under gentle traction. Also maintains finger tendon health between sessions.",
                    },
                ],
            },
            {
                "title": "Upper Body Mobility",
                "time": "4 min",
                "bonus": False,
                "exercises": [
                    {
                        "name": "Chest/Pec Stretch",
                        "detail": "Stand in doorframe, arm at 90°, lean forward. Try at different heights — high, mid, low.",
                        "sets": "30s/side",
                        "why": "Tight pecs pull the shoulder into internal rotation — feeding directly into impingement. Climbers almost never stretch these.",
                    },
                    {
                        "name": "Lat & Shoulder Stretch",
                        "detail": "Kneel facing wall, both hands on wall overhead. Sink your chest toward the floor. Don't let the lower back arch.",
                        "sets": "30s",
                        "why": "Tight lats are one of the most common and overlooked causes of shoulder impingement in climbers.",
                    },
                    {
                        "name": "Neck Lateral Stretch",
                        "detail": "Ear toward shoulder, gentle hand pressure on top of head. Other hand pressed toward the floor.",
                        "sets": "20s/side",
                        "why": "Upper trap tension from keyboard posture creates a tension chain up to the shoulder. This breaks it before it contributes to impingement.",
                    },
                    {
                        "name": "Thoracic Rotation",
                        "detail": "Seated, hand behind head. Rotate elbow to ceiling. The movement comes from mid-back, not lower back.",
                        "sets": "10/side",
                        "why": "Restores thoracic mobility lost from desk posture. A stiff thorax makes the shoulder compensate — and compensating is what causes impingement.",
                    },
                ],
            },
            {
                "title": "Push/Pull Strength",
                "time": "8 min",
                "bonus": True,
                "exercises": [
                    {
                        "name": "Push-Ups",
                        "detail": "Full range, core locked. 3s descent. Pause at the bottom for 1s if you want more challenge.",
                        "sets": "3×8-12",
                        "why": "Balances climbing's pulling dominance. Also trains serratus anterior — critical for the scapular control your shoulder needs.",
                    },
                    {
                        "name": "Prone Superman",
                        "detail": "Face down, arms extended overhead. Lift arms, chest, and legs simultaneously. Hold 3s at top.",
                        "sets": "3×10",
                        "why": "Posterior chain — lower back, glutes, rear shoulders. The upper back component complements your Y-T-W and builds endurance in the scapular stabilisers.",
                    },
                    {
                        "name": "Dumbbell Reverse Fly",
                        "detail": "Hinge forward, back flat, 2kg in each hand. Raise arms out to sides like wings. Squeeze shoulder blades at the top.",
                        "sets": "3×15",
                        "why": "Posterior deltoid and mid trap without any biceps tendon load. Better option than rows while your elbow is recovering.",
                    },
                ],
            },
            {
                "title": "Splits Warm-Up",
                "time": "5 min",
                "bonus": True,
                "exercises": [
                    {
                        "name": "Kneeling Hip Flexor Stretch",
                        "detail": "Rear knee down, front foot flat. Tuck pelvis under (posterior tilt), lean forward slightly. Feel it in the front of the rear hip.",
                        "sets": "45s/side",
                        "why": "Tight hip flexors are the number one limiter for front splits. The pelvic tilt is crucial — without it you are just stretching the quad.",
                    },
                    {
                        "name": "Half Splits",
                        "detail": "From lunge, shift hips back and straighten the front leg. Hinge forward with a flat back.",
                        "sets": "45s/side",
                        "why": "Hamstring flexibility in the exact position that transfers to front splits and heel hooks.",
                    },
                ],
            },
        ],
    },

    "training_b": {
        "label": "Training B — Lower & Core",
        "subtitle": "Leg strength, core stability, elbow and biceps rehab",
        "icon": "🏋",
        "color": "#9b59b6",
        "sections": [
            {
                "title": "Elbow & Biceps Rehab",
                "time": "6 min",
                "bonus": False,
                "exercises": [
                    {
                        "name": "Isometric Biceps Hold",
                        "detail": "Seated, elbow bent at 90°, 2kg in hand. Hold completely still. Focus on the muscle contracting, not the joint.",
                        "sets": "3×35s/arm",
                        "why": "Isometric loading is the safest entry point for tendon rehab. It drives collagen repair without the irritation risk of movement under load.",
                    },
                    {
                        "name": "Eccentric Biceps Curls",
                        "detail": "Curl up with both arms together, lower with just one arm over 3-4s. Keep it very light — 2kg is the right weight.",
                        "sets": "2×8/arm",
                        "why": "Eccentric loading remodels tendon collagen. Same principle as your wrist eccentrics — this is how bicipital tendinopathy is rehabilitated.",
                    },
                    {
                        "name": "Supination Strengthening",
                        "detail": "Forearm on knee, palm down, 2kg dumbbell vertical. Slowly rotate palm to face up. Control the return.",
                        "sets": "2×10/arm",
                        "why": "Weak supinators shift load onto the biceps tendon during any palm-up grip. Strengthening them reduces that transfer.",
                    },
                    {
                        "name": "Pronation Strengthening",
                        "detail": "Forearm on knee, palm up, 2kg dumbbell vertical. Slowly rotate palm to face down. Control the return.",
                        "sets": "2×10/arm",
                        "why": "Targets pronator teres — the muscle in your medial elbow area that flares during explosive climbing moves.",
                    },
                ],
            },
            {
                "title": "Core & Stability",
                "time": "6 min",
                "bonus": False,
                "exercises": [
                    {
                        "name": "Dead Bugs",
                        "detail": "On back, arms up, knees at 90°. Extend opposite arm and leg until nearly flat. Press lower back into the floor the entire time.",
                        "sets": "3×8/side",
                        "why": "Deep core stability that transfers directly to climbing. Without it, force leaks through your torso into the shoulder and wrist.",
                    },
                    {
                        "name": "Plank",
                        "detail": "Forearms down. Squeeze glutes, quads, and abs simultaneously. This is active tension — not passive hanging.",
                        "sets": "2×40s",
                        "why": "Core as a rigid unit under sustained load. Directly transfers to maintaining body tension on steep routes.",
                    },
                    {
                        "name": "Glute Bridge",
                        "detail": "On back, knees bent, feet flat. Drive hips to ceiling. Squeeze glutes hard at top. Hold 2s each rep.",
                        "sets": "3×15",
                        "why": "Weak glutes force the lower back and hip flexors to compensate — placing load on the spine that limits high foot placement.",
                    },
                ],
            },
            {
                "title": "Lower Body Mobility",
                "time": "3 min",
                "bonus": False,
                "exercises": [
                    {
                        "name": "Deep Squat Hold",
                        "detail": "Feet wide, toes out. Sink deep, elbows push knees out from inside. Breathe and let it open.",
                        "sets": "60s",
                        "why": "Hip and ankle mobility for high feet and heel hooks. Progress is measured in how upright you can stay.",
                    },
                    {
                        "name": "Calf & Ankle Stretch",
                        "detail": "Foot against wall base, drive knee over toes. Heel stays down. Try with straight leg then bent (two different muscles).",
                        "sets": "30s/side each",
                        "why": "Ankle dorsiflexion directly improves footwork on slabs and reduces how much you grip with your hands.",
                    },
                ],
            },
            {
                "title": "Leg Strength",
                "time": "8 min",
                "bonus": True,
                "exercises": [
                    {
                        "name": "Split Squats",
                        "detail": "Rear foot on floor behind you, front foot forward. Lower slowly (3s down). Stay upright — resist the urge to lean forward.",
                        "sets": "3×10/leg",
                        "why": "Strong legs mean less arm reliance on the wall. Single-leg builds ankle and knee stability for precise foot placement.",
                    },
                    {
                        "name": "Single-Leg Calf Raises",
                        "detail": "Stand on one foot on a step edge. Lower heel below step, rise all the way up. Slow and controlled.",
                        "sets": "3×15/leg",
                        "why": "Calf and Achilles strength for edging and smearing. Weak calves cause heel drop and lost foot contact.",
                    },
                    {
                        "name": "Lateral Lunge",
                        "detail": "Step wide to one side, sink into that hip. Other leg stays straight. Push back to centre with the working leg.",
                        "sets": "3×8/side",
                        "why": "Hip abductor strength for stemming and wide foot placements. Also stretches the adductors — progress toward middle split.",
                    },
                ],
            },
            {
                "title": "Splits — Middle",
                "time": "5 min",
                "bonus": True,
                "exercises": [
                    {
                        "name": "Pancake Stretch",
                        "detail": "Seated, legs in a wide V. Hinge forward from the hips with a flat back. Walk hands forward on the floor.",
                        "sets": "60s",
                        "why": "Adductors and hamstrings simultaneously — the two groups limiting middle splits and wide stemming positions.",
                    },
                    {
                        "name": "Middle Split Progression",
                        "detail": "Stand and slide feet wide — hands on furniture for support. Sink slowly to your end range. Breathe and hold.",
                        "sets": "60s",
                        "why": "Flexibility gains come from consistent time at full stretch. Even 2-3mm per session adds up fast with daily frequency.",
                    },
                ],
            },
        ],
    },

    "flex": {
        "label": "Flex Day — Full Body",
        "subtitle": "Head-to-toe stretch and splits progression",
        "icon": "🧘",
        "color": "#e8b84b",
        "sections": [
            {
                "title": "Upper Body",
                "time": "5 min",
                "bonus": False,
                "exercises": [
                    {
                        "name": "Neck Lateral Stretch",
                        "detail": "Ear toward shoulder, hand gently adds pressure. Other hand pressed toward the floor.",
                        "sets": "20s/side",
                        "why": "Releases upper trap tension from keyboard and chalk-bag posture. Also reduces referred tightness into the shoulder.",
                    },
                    {
                        "name": "Chest/Pec Stretch",
                        "detail": "Arm at 90° in a doorframe, lean into the stretch. Try three heights — shoulder level, above, below.",
                        "sets": "30s/side",
                        "why": "Chronically tight pecs pull the shoulder into internal rotation — a major impingement driver. Climbers almost never stretch them.",
                    },
                    {
                        "name": "Lat & Shoulder Stretch",
                        "detail": "Kneel facing wall, hands on wall overhead. Sink chest toward the floor. Hold.",
                        "sets": "30s",
                        "why": "Tight lats are one of the most common causes of shoulder impingement in climbers. This is the antidote.",
                    },
                    {
                        "name": "Thoracic Rotation",
                        "detail": "Hand behind head, rotate elbow to ceiling. Hold 2s. Movement from mid-back, not lower back.",
                        "sets": "10/side",
                        "why": "Restores thoracic mobility lost from desk posture — essential to keep the shoulder from compensating.",
                    },
                    {
                        "name": "Upper Back Cat-Cow",
                        "detail": "Hands and knees. Round just the upper back to the ceiling (cat), then drop it toward the floor (cow). Isolate the thoracic spine.",
                        "sets": "10 slow reps",
                        "why": "Active mobility through the full thoracic range. Maintains the flexibility gained from rotation work.",
                    },
                ],
            },
            {
                "title": "Lower Body",
                "time": "6 min",
                "bonus": False,
                "exercises": [
                    {
                        "name": "Deep Squat Hold",
                        "detail": "Feet wide, toes out. Sink deep, use doorframe if needed. Breathe and let the hips open over time.",
                        "sets": "60s",
                        "why": "Hips, ankles, and lower back simultaneously. Probably the highest-ROI mobility exercise for climbing.",
                    },
                    {
                        "name": "Pigeon Pose",
                        "detail": "Front shin across the mat, rear leg extended. Fold forward over the front shin. Breathe into the hip.",
                        "sets": "60s/side",
                        "why": "Deep hip external rotators for flagging and hip turnout. Limited rotation forces compensation through the spine and shoulders.",
                    },
                    {
                        "name": "Frog Stretch",
                        "detail": "Hands and knees, slide knees wide (feet pointing out). Sink hips toward floor. Don't force it — let gravity work.",
                        "sets": "60s",
                        "why": "Hip abduction stretch — stemming, rock-overs, mantles. Keeps your centre of gravity close to the wall.",
                    },
                    {
                        "name": "Standing Forward Fold",
                        "detail": "Feet hip-width. Hinge from hips, let the head and neck hang completely. Soft knees if needed.",
                        "sets": "45s",
                        "why": "Full posterior chain decompression — hamstrings, calves, lower back, neck. Perfect after any training session.",
                    },
                    {
                        "name": "Calf & Ankle Stretch",
                        "detail": "Foot against wall base, drive knee forward over toes. Straight leg (gastrocnemius) then bent knee (soleus).",
                        "sets": "30s/side each",
                        "why": "Both calf muscles are needed for full ankle dorsiflexion. Better footwork on anything technical.",
                    },
                ],
            },
            {
                "title": "Hip Flexors & Hamstrings",
                "time": "5 min",
                "bonus": False,
                "exercises": [
                    {
                        "name": "Kneeling Hip Flexor Stretch",
                        "detail": "Rear knee down, front foot flat. Posteriorly tilt the pelvis (tuck under), lean forward gently.",
                        "sets": "45s/side",
                        "why": "Tight hip flexors are the number one limit for front splits. The pelvic tilt is the key — without it you are just stretching the quad.",
                    },
                    {
                        "name": "Half Splits",
                        "detail": "From lunge, shift hips back, straighten front leg. Hinge forward with a flat back. Walk hands forward.",
                        "sets": "45s/side",
                        "why": "Hamstring flexibility in the position that transfers directly to front splits and heel hooks at head height.",
                    },
                    {
                        "name": "Seated Hamstring Stretch",
                        "detail": "One leg straight, one bent foot to inner thigh. Hinge forward from hips (flat back) over the straight leg.",
                        "sets": "45s/side",
                        "why": "Targets the hamstring insertion from a different angle than half splits — the two together cover the full muscle.",
                    },
                ],
            },
            {
                "title": "Splits Progression",
                "time": "10 min",
                "bonus": True,
                "exercises": [
                    {
                        "name": "Front Split Progression",
                        "detail": "Slide into your deepest front split. Support through hands on the floor. Breathe and hold at true end range.",
                        "sets": "60s/side",
                        "why": "Time at end range drives flexibility adaptation. Don't bounce — a sustained hold changes the tissue. Heel hooks at head height are the payoff.",
                    },
                    {
                        "name": "Pancake Stretch",
                        "detail": "Seated, legs wide in V. Flat back, hinge from hips. Walk hands forward on the floor. Hold.",
                        "sets": "60s",
                        "why": "Adductors and hamstrings together — the two groups limiting middle splits and wide stemming.",
                    },
                    {
                        "name": "Middle Split Progression",
                        "detail": "Stand and slide feet wide. Hands on furniture for support. Sink slowly to your end range. Breathe. Hold.",
                        "sets": "60s",
                        "why": "The payoff for all the individual work. Consistency here is what moves the needle — even small gains per session compound.",
                    },
                ],
            },
        ],
    },

    "presleep_general": {
        "label": "General Wind-Down",
        "subtitle": "Full body release — decompress, breathe, let the day go",
        "icon": "🌙",
        "color": "#7a8bb8",
        "sections": [
            {
                "title": "Upper Body Release",
                "time": "6 min",
                "bonus": False,
                "exercises": [
                    {
                        "name": "Neck Lateral Stretch",
                        "detail": "Ear toward shoulder, let the weight of your hand add a gentle pull. 30s each side. No forcing.",
                        "sets": "30s/side",
                        "why": "Upper trap tension from sitting accumulates silently all day. Release it now and you will sleep with your shoulders lower.",
                    },
                    {
                        "name": "Upper Back Cat-Cow",
                        "detail": "Hands and knees. Round only the upper and mid back — not the lower. One slow breath per rep.",
                        "sets": "10 slow reps",
                        "why": "Decompresses the thoracic discs after hours upright. Slow movement activates the parasympathetic nervous system.",
                    },
                    {
                        "name": "Chest/Pec Stretch",
                        "detail": "Arm at 90° in a doorframe, lean gently into the stretch. Try all three heights. Breathe into the opening.",
                        "sets": "30s/side",
                        "why": "The chest closes all day at a desk. Opening it before bed allows fuller, slower breathing — the foundation of deep sleep.",
                    },
                    {
                        "name": "Child's Pose",
                        "detail": "Sit back toward heels, arms forward on the floor. Breathe slowly into your lower back. Feel it expand with each inhale.",
                        "sets": "60s",
                        "why": "The body knows this shape as rest. The gentle forward fold signals safety to the nervous system.",
                    },
                ],
            },
            {
                "title": "Hips & Lower Body",
                "time": "8 min",
                "bonus": False,
                "exercises": [
                    {
                        "name": "Deep Squat Hold",
                        "detail": "Sink slowly, hold a doorframe. Close your eyes. Breathe into the hips. No effort — just weight and gravity.",
                        "sets": "60s",
                        "why": "Releases accumulated tension in the hips, lower back, and ankles. Longer holds before sleep drive more release than rushed reps.",
                    },
                    {
                        "name": "Pigeon Pose",
                        "detail": "Bring one shin across, lower all the way down. Close your eyes. Breathe. Stay longer than usual — you have the time.",
                        "sets": "90s/side",
                        "why": "The hip rotators hold tension invisibly all day. Sleep gives no opportunity to release it — this does.",
                    },
                    {
                        "name": "Standing Forward Fold",
                        "detail": "Hinge from hips, let everything hang completely. Head, neck, arms — fully loose. Breathe out to go deeper.",
                        "sets": "60s",
                        "why": "Full posterior chain decompression. The weight of the upper body gently tractions the whole spine.",
                    },
                ],
            },
            {
                "title": "Final Release",
                "time": "3 min",
                "bonus": False,
                "exercises": [
                    {
                        "name": "Cat-Cow",
                        "detail": "Full spine — tailbone to neck. Slow breath with each movement. Soften everything that was tight.",
                        "sets": "10 slow reps",
                        "why": "A gentle bookend that moves every vertebra slowly. Signals the body that the day is done.",
                    },
                    {
                        "name": "Child's Pose",
                        "detail": "Final hold. Arms forward. Eyes closed. Breathe slow and deep. Stay as long as you like.",
                        "sets": "90s",
                        "why": "Ending here — held long — makes the transition to sleep easier. There is nothing more to do.",
                    },
                ],
            },
        ],
    },

    "presleep_splits": {
        "label": "Splits Progression",
        "subtitle": "Flexibility before bed — long passive holds drive real gains overnight",
        "icon": "🌙",
        "color": "#7a8bb8",
        "sections": [
            {
                "title": "Hip Flexors",
                "time": "8 min",
                "bonus": False,
                "exercises": [
                    {
                        "name": "Kneeling Hip Flexor Stretch",
                        "detail": "Rear knee down. Tuck the pelvis under hard — this is the key. Lean forward gently. Deepen with each exhale.",
                        "sets": "90s/side",
                        "why": "Tight hip flexors are the number one limiter for front splits. The pelvic tuck is non-negotiable — without it you stretch the quad, not the flexor. Before sleep the nervous system is quieter — use that.",
                    },
                    {
                        "name": "Half Splits",
                        "detail": "From the lunge, shift hips back and straighten the front leg. Flat back — hinge from the hips, not by rounding. Walk hands forward.",
                        "sets": "90s/side",
                        "why": "Hamstring flexibility in the exact position that transfers to front splits. The body is less guarded before sleep — you will find more range here than in the morning.",
                    },
                ],
            },
            {
                "title": "Hamstrings & Adductors",
                "time": "8 min",
                "bonus": False,
                "exercises": [
                    {
                        "name": "Seated Hamstring Stretch",
                        "detail": "One leg straight, one foot to inner thigh. Sit tall first, then hinge from hips. Keep the back flat — stop before it rounds.",
                        "sets": "90s/side",
                        "why": "Targets the hamstring from a different angle than half splits — together they cover the full muscle length. Longer holds before bed drive more connective tissue adaptation.",
                    },
                    {
                        "name": "Frog Stretch",
                        "detail": "Hands and knees, slide knees wide, feet out in line. Lower hips toward the floor on forearms. Breathe and let gravity work.",
                        "sets": "2 min",
                        "why": "The primary adductor stretch for middle splits. Two minutes here is where real gains come from. Do not bounce or force.",
                    },
                    {
                        "name": "Pancake Stretch",
                        "detail": "Legs wide in a V, sit tall, hinge from hips with a flat back. Walk hands forward on the floor. Stop before the back rounds.",
                        "sets": "90s",
                        "why": "Adductors and hamstrings simultaneously — the two groups that limit middle splits. Progress is slow but it comes with consistency.",
                    },
                ],
            },
            {
                "title": "Split Holds",
                "time": "8 min",
                "bonus": False,
                "exercises": [
                    {
                        "name": "Front Split Progression",
                        "detail": "Slide into your deepest front split, hands on the floor beside your hips. Breathe and hold at true end range. Square your hips.",
                        "sets": "90s/side",
                        "why": "Time at end range is what changes tissue. 90 seconds before sleep — when muscles are less guarded — is worth more than 30 seconds during the day.",
                    },
                    {
                        "name": "Middle Split Progression",
                        "detail": "Slide feet wide, support with hands on the floor. Sink slowly. Keep the torso upright. Hold your true end range.",
                        "sets": "2 min",
                        "why": "The payoff for all the adductor work above. Two minutes here, consistently, is what moves the needle. Even small nightly gains compound fast.",
                    },
                ],
            },
        ],
    },

    "presleep_upper": {
        "label": "Upper Body Flexibility",
        "subtitle": "Shoulders, chest, neck and thoracic — undo the day's desk posture",
        "icon": "🌙",
        "color": "#7a8bb8",
        "sections": [
            {
                "title": "Neck & Chest",
                "time": "7 min",
                "bonus": False,
                "exercises": [
                    {
                        "name": "Neck Lateral Stretch",
                        "detail": "Ear toward shoulder, gentle hand pressure on top of head. Other hand pressed toward the floor to anchor the shoulder down. 45s each side.",
                        "sets": "45s/side",
                        "why": "The upper traps shorten all day from keyboard posture. Longer holds before sleep give time for the nervous system to stop guarding — you'll access more range.",
                    },
                    {
                        "name": "Chest/Pec Stretch",
                        "detail": "Arm at 90° in doorframe, lean gently into the stretch. Hold at all three heights — shoulder, above, below. Breathe into each position.",
                        "sets": "45s/side",
                        "why": "Tight pecs pull the shoulders into internal rotation and feed into impingement. This is the direct antidote to a day at a desk or on a wall.",
                    },
                    {
                        "name": "Lat & Shoulder Stretch",
                        "detail": "Kneel facing a wall, both hands on the wall at chest height. Sink your chest toward the floor. Let gravity do the work.",
                        "sets": "60s",
                        "why": "Tight lats are one of the most common causes of shoulder impingement in climbers. Extended hold before sleep allows deeper release than a quick daytime stretch.",
                    },
                ],
            },
            {
                "title": "Thoracic Spine",
                "time": "7 min",
                "bonus": False,
                "exercises": [
                    {
                        "name": "Thoracic Rotation",
                        "detail": "Seated, hand behind head. Rotate your elbow toward the ceiling. Hold 2s at top. The movement comes from mid-back — not lower back.",
                        "sets": "15/side",
                        "why": "A stiff thoracic spine compensates through the shoulder and lower back. Consistent nightly rotation work is the most effective way to reclaim this range.",
                    },
                    {
                        "name": "Upper Back Cat-Cow",
                        "detail": "Hands and knees. Round only the upper and mid back to the ceiling, then drop it toward the floor. Isolate the thoracic spine. One breath per rep.",
                        "sets": "12 slow reps",
                        "why": "Active thoracic mobility through the full range. Slow repetition before sleep builds the movement pattern while reinforcing the parasympathetic response.",
                    },
                    {
                        "name": "Child's Pose",
                        "detail": "Sit back toward heels, arms extended forward. Let the upper back round gently. Breathe into the space between your shoulder blades.",
                        "sets": "90s",
                        "why": "Decompresses the thoracic spine from end-range extension into full flexion — the opposite of sitting. The long hold lets the erectors fully release.",
                    },
                ],
            },
            {
                "title": "Wrist & Forearm",
                "time": "5 min",
                "bonus": False,
                "exercises": [
                    {
                        "name": "Prayer Stretch & Reverse",
                        "detail": "Palms together, lower toward waist. Then backs of hands together, raise toward chest. 30s each direction. Breathe.",
                        "sets": "30s each",
                        "why": "Climbers and keyboard users both accumulate flexor tightness. Consistent nightly stretching is how you stay ahead of it without needing physiotherapy.",
                    },
                    {
                        "name": "Dorsal Wrist Mobilisation",
                        "detail": "Back of hand flat on a table, fingers toward you. Lean your bodyweight gently forward. Hold without forcing. Try a few different hand angles.",
                        "sets": "3×20s",
                        "why": "Opens the dorsal wrist capsule that gets compressed during slopers, crimps, and typing. One of the highest-value daily habits for wrist longevity.",
                    },
                ],
            },
        ],
    },

    "recovery": {
        "label": "Recovery Day",
        "subtitle": "Light movement and prehab maintenance — no strain",
        "icon": "🌿",
        "color": "#6abf8a",
        "sections": [
            {
                "title": "Wrist & Forearm",
                "time": "4 min",
                "bonus": False,
                "exercises": [
                    {
                        "name": "Wrist Circles",
                        "detail": "10 each direction, each wrist. Very slow today.",
                        "sets": None,
                        "why": "Daily wrist circles maintain synovial fluid distribution even on recovery days. Takes 30 seconds.",
                    },
                    {
                        "name": "Prayer Stretch & Reverse",
                        "detail": "Palms together, then backs of hands together. 20s each. Gentle only.",
                        "sets": "2×20s",
                        "why": "Light stretching on recovery days maintains tissue length without adding training stress.",
                    },
                    {
                        "name": "Finger Extensor Band",
                        "detail": "Light version — just 2 sets today.",
                        "sets": "2×15/hand",
                        "why": "These recover fast. Even on rest days, a light set maintains the flexor/extensor balance that protects your wrist.",
                    },
                    {
                        "name": "Dorsal Wrist Mobilisation",
                        "detail": "Back of hand on table, press down gently. Hold without forcing it.",
                        "sets": "2×20s",
                        "why": "Stretch only today — maintains joint capsule pliability between sessions without adding stress.",
                    },
                ],
            },
            {
                "title": "Shoulder & Neck",
                "time": "4 min",
                "bonus": False,
                "exercises": [
                    {
                        "name": "Wall Slides",
                        "detail": "Motor control only today — slow and precise. Not a strength exercise.",
                        "sets": "2×10",
                        "why": "Reinforces the scapular movement pattern without any fatigue. Frequency builds the neuromuscular habit.",
                    },
                    {
                        "name": "Side-Lying External Rotation",
                        "detail": "Left side focus. Light and controlled. No weight today.",
                        "sets": "2×12",
                        "why": "Daily infraspinatus frequency matters more than intensity. Even light reps accumulate the volume needed.",
                    },
                    {
                        "name": "Neck Lateral Stretch",
                        "detail": "Ear to shoulder, gentle hand pressure, other hand toward floor.",
                        "sets": "20s/side",
                        "why": "Daily neck release — especially important given your keyboard workload. Prevents the tension chain that feeds into shoulder issues.",
                    },
                ],
            },
            {
                "title": "Full Body Light",
                "time": "4 min",
                "bonus": False,
                "exercises": [
                    {
                        "name": "Cat-Cow",
                        "detail": "Hands and knees. Round spine to ceiling (cat), drop to floor (cow). Move slowly through the whole spine.",
                        "sets": "10 slow reps",
                        "why": "Spinal mobility and lower back decompression. A gentle way to move every vertebra without loading anything.",
                    },
                    {
                        "name": "Child's Pose",
                        "detail": "Kneel, sit back toward heels, arms extended forward on floor. Breathe into your lower back.",
                        "sets": "30s",
                        "why": "Full posterior chain decompression. One of the best recovery stretches — nothing strenuous, pure release.",
                    },
                    {
                        "name": "Deep Squat Hold",
                        "detail": "Sink in and breathe. Relax the hips. Use a doorframe if needed.",
                        "sets": "45s",
                        "why": "Flexibility is built through frequency. Recovery days are underrated for hip and ankle progress.",
                    },
                    {
                        "name": "Pigeon Pose",
                        "detail": "Each side. Muscles are less guarded on rest days — you may find extra range today.",
                        "sets": "45s/side",
                        "why": "Hip rotator maintenance. Lower neural guard on recovery days often means deeper stretch available.",
                    },
                ],
            },
        ],
    },
}

# Rolling cycle — climbing days insert without advancing this
CYCLE = ["training_a", "recovery", "training_b", "recovery", "flex", "rest"]

# Presleep subtypes — shown via the night menu, not numbered on main screen
PRESLEEP_TYPES = ["presleep_general", "presleep_splits", "presleep_upper"]

# Day types that have routines (rest has no exercises)
DAY_ORDER = ["climbing", "training_a", "training_b", "flex", "recovery"] + PRESLEEP_TYPES

# Display info for rest (no routine, logged directly from main screen)
REST_INFO = {
    "label": "Rest Day",
    "icon": "😴",
    "color": "#555555",
}

CYCLE_LABELS = {
    "training_a":     "Training A",
    "recovery":       "Recovery",
    "training_b":     "Training B",
    "flex":           "Flex Day",
    "rest":           "Rest",
    "presleep_general": "General Wind-Down",
    "presleep_splits":  "Splits Progression",
    "presleep_upper":   "Upper Body Flexibility",
}
