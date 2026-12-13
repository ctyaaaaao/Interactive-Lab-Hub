# Recipe in Motion

### Cooking guidance through wearable gestures and utensil sensing

![Recipe in Motion: wearable sensors, utensil station, and recipe interface](img/product.JPG)

**Individual report:** Tzu-Yao Chang (`tc845`)  
**Team:** Jianing Li, Aurora Jiaxin Shen, and Tzu-Yao Chang  
**Course:** Cornell Tech — Developing & Designing Interactive Devices, Fall 2026

Recipe in Motion is an interactive cooking prototype for making a scallion egg pancake. It combines a recipe webpage, head and hand motion sensors, and a station that detects whether utensils have been picked up or returned. Our goal was to help a cook follow instructions while their hands are occupied with ingredients and tools.

My main contribution was **utensil detection and communication**: connecting the physical tool station to the rest of the system. This report describes the shared project from that perspective, including the material-related sensing problem I worked on and what we learned during guided user testing.


## The cooking experience

The cook wears a sensor-equipped chef's hat and hand sensors and follows one action at a time on the webpage. The utensil station has designated positions for a knife, chopsticks, spatula, salt grinder, and pepper grinder. Proximity readings provide evidence that a tool has left or returned to its position.

The intended interaction connects three kinds of input:

| Input | Role in the recipe |
|---|---|
| Head gestures | Confirm an action, move forward, or undo/go back |
| Hand motion | Provide movement feedback for actions such as chopping, stirring, twisting, and flipping |
| Utensil presence | Help the interface acknowledge tool pickup and return during the relevant step |

In the team's interaction mapping, a forward nod confirms completion, a rightward gesture advances, and a leftward gesture provides undo/back navigation. The webpage also provides manual controls. During testing, we used those controls when repeated head gestures did not succeed.

The recipe moves through chopping scallion, combining ingredients, seasoning, stirring, preparing the pan, cooking, flipping, and plating. The user remains responsible for judging whether a cooking action is complete. Tool presence and detected movement do not establish food doneness or ingredient quantity.

## My contribution: making utensils part of the interface

I focused on detecting whether an object was placed at its assigned station and communicating that state to the recipe system. Rather than requiring the user to press a button after every pickup, the physical station supplies an additional input to the interface.

### Presence sensing

We used proximity sensors to distinguish an occupied tool position from an empty one. These readings indicate nearby objects rather than a calibrated measurement of distance. Each sensor is associated with a known tool location; the system does not identify arbitrary utensils anywhere on the table.

An important problem emerged with the **glass salt and pepper containers**. Their material made presence detection unreliable. We addressed this by adding tape underneath the salt container, providing a more detectable surface. This was a small physical change with a direct effect on the sensing setup: the object and its surface were part of the interaction design, not just props placed above the electronics.

The confirmed intervention was tape beneath the salt container. The available record does not separately establish what modification, if any, was made to the pepper container.

### Communication with the recipe system

The team's documented architecture uses a Raspberry Pi to acquire utensil readings and publish their state through MQTT. A bridge normalizes the utensil messages and delivers updates to the browser using server-sent events. A separate Raspberry Pi handles wearable motion sensing.

```mermaid
flowchart LR
    A[Utensil proximity sensors] --> B[Utensil Raspberry Pi]
    B -->|MQTT| C[Bridge]
    D[Wearable motion sensors] --> E[Motion Raspberry Pi]
    E --> C
    C -->|Server-sent events| F[Recipe webpage]
    F --> G[Visual and audio feedback]
```

My work centered on the utensil sensing and communication portion. Wearable recognition, webpage behavior, and the final interaction were developed together with my teammates.

## How the prototype developed

The project began with a broader interest in movement-based interaction for situations where hands are busy. The team narrowed that idea to a single recipe so that tool choices, physical movements, and screen instructions could be developed around a concrete task.

### From bench tests to a wearable setup

![Early sensor setup with modules temporarily mounted on cardboard](img/test_sensors.jpg)

*Early sensor testing setup. Temporary mounting made the electronics accessible during development.*

![Team assembling and adjusting the wearable prototype](img/test_process.jpg)

*Wearable assembly and adjustment during development, before the final product arrangement.*

![Internal rehearsal with the recipe interface and wearable sensors](img/self_test2.jpg)

*Internal rehearsal with the head and hand sensors alongside the recipe webpage.*

![Team member rehearsing the stirring interaction](img/self_test.jpg)

*Internal interaction testing with the stirring instruction visible on the screen. Team rehearsals are separate from the five external user tests described below.*

### Changes and what motivated them

| Problem or design need | Response | What we learned |
|---|---|---|
| The original concept covered too many possible activities | Focus on one scallion egg pancake recipe | A concrete task made the required tools and interactions easier to define |
| Glass seasoning containers were difficult to detect reliably | Add tape beneath the salt container | Surface material affects proximity sensing and must be tested with the actual object |
| Head commands sometimes failed repeatedly | Provide guidance and use the webpage controls when needed | A fallback kept a session moving, but facilitator assistance remained part of the tested experience |
| Utensil detection stopped working during final testing | Restart the system; detection resumed | Restarting restored operation in that instance; the underlying cause remains unconfirmed |
| Users wanted feedback closer to the cooking task | Identify a physical status cue as a future direction | Touch-free input alone does not remove the need to look away at a screen |

Original student sketches and early notes should be added here if available. The photographs above document development and assembly, but do not replace the original ideation record.

## Testing with five users

We tested the prototype with **five people outside the team**. Each went through all recipe steps, with guidance from team members during the process. These were facilitated sessions, so they do not demonstrate independent completion without assistance. The exact test date has not yet been recorded in this draft.

![Guided user testing at the cooking station](img/user_test1.jpg)

*A guided testing session with the assembled cooking station and wearable prototype.*

![Participant stirring while wearing the prototype](img/user_test2.jpg)

*A participant using chopsticks to stir while wearing the prototype, with facilitators nearby.*

### What happened during testing

**Utensil detection required a restart.** The sensing system malfunctioned during the final user tests. We restarted it, after which it worked again. We suspected that the problem might be related to having left the system running for a long time, but we did not establish a root cause. This experience exposed a reliability issue that should be investigated through longer-duration testing.

**Head commands were difficult for some users.** Successful input depended on performing the movement at a particular angle. Users sometimes tried several times without triggering the intended command. We provided guidance, and when repeated attempts still failed, we advanced the recipe manually through the webpage. Those interventions were part of the session and should not be counted as successful gesture recognition.

**Users asked for a physical indication of progress or correctness.** Several users felt that relying on the webpage was not helpful enough while cooking. They suggested a physical object that could indicate whether they were at the correct step or whether their action had been accepted. This feedback suggests that the next version should bring status feedback closer to the workspace.

These observations are qualitative. We did not record per-command success counts, independent completion rates, or timed recovery measurements, so this report does not assign numerical accuracy or usability scores.

### Testing video

[Watch the original user-testing clip](media/user_test.MOV)

The clip records a participant wearing the assembled prototype at the cooking station with facilitators nearby. Sampled frames show head-position changes early in the clip, pouring water around 25 seconds, and handling the flour bag near the end. The laptop faces away from the camera, so the clip does not make the interface response readable or independently verify which commands were accepted. It documents a portion of a session rather than the entire recipe.

For a clearer demonstration, add a short recording that shows the participant and readable interface together: pick up a tool, show the resulting tool-state change, perform a head command, and show its response. Identify any manual assistance. The existing clip should remain available as the original test record.

## Project plan and materials

### Big idea and final scope

The project explores how explicit body commands, cooking movements, and tool context can work together in a recipe guide. The final scope is one recipe, a wearable sensing setup, five instrumented utensil positions, and a webpage with visual and audio feedback.

### Development timeline

The dated entries below come from the team's development report. They describe shared work rather than claiming that every task was performed by me.

| Period | Milestone |
|---|---|
| November 11 — planned | Select the project direction |
| Week of November 16 | Explore sensor types, placement, and connections |
| November 21 | Record a developer motion test |
| November 22–23 | Integrate motion, utensil messages, and the recipe interface |
| November 30 | Consolidate operation of the two Pis and laptop |
| December 7 | Iterate on voice guidance |
| Final testing - Decembet 7 | Run guided sessions with five external users; record faults and feedback |

### Parts needed

The following list follows the shared technical report. Exact breakout versions, sensor-to-channel assignments, adapters, and supply details must be checked against the archived build documentation.

| Quantity | Part | Purpose |
|---:|---|---|
| 2 | Raspberry Pis, storage, and appropriate power supplies | Separate wearable and utensil acquisition |
| 2 | TCA9548A-compatible I²C multiplexers | Connect sensors on separate channels |
| 4 | APDS9960 proximity breakouts | Knife, chopsticks, spatula, and salt positions |
| 1 | VCNL4040 proximity breakout | Pepper position |
| 2 | LSM6DS3-family motion breakouts | Left hand and forehead |
| 1 | BNO055 motion breakout | Right hand |
| 1 | MSA311 accelerometer breakout | Right temple |
| 1 | Laptop and network connection | Recipe interface and system communication |
| As needed | Cables, adapters, tape, mounting materials, chef's hat, wearable garment, and gloves | Assembly and sensor mounting |
| 1 set | Utensils, seasoning containers, bowl, board, pan, and cooking equipment | Recipe workspace |
| Per session | Scallion, egg, flour, water, oil, salt, and optional pepper | Recipe ingredients |

### Fall-back plan

The webpage's manual controls allow a facilitator to continue the recipe when a sensed input fails. We used this fallback during user testing when head gestures were not accepted. For the utensil fault, restarting restored operation. Future testing should record each intervention and distinguish sensing failures from communication failures.

## Rebuilding and archiving the system

The finished submission must retain a full copy of the final implementation in my own lab repository. The supplied teammate README names the following files and folders; they are an archive checklist until the actual source has been copied here and verified.

| Area | Items named in the shared implementation report |
|---|---|
| Utensil acquisition and publishing | `pi-utensils/`, its dependencies, and sensor configuration |
| Bridge and message handling | `bridge/sensor_bridge.py`, `bridge/utensil_mqtt.py`, bridge dependencies |
| Wearable acquisition and recognition | `motion_capture.py`, `motion_live.py`, `safe_mux.py`, `sensor_recovery.py` |
| Recipe and interface | `src/`, `public/`, package manifest and lockfile |
| Interaction design assets | Illustrations, styles, audio, and action/tool mappings |
| Reconstruction instructions | Wiring/channel map, sensor mounting orientation, installation, startup, and troubleshooting |
| Verification | Tests, representative event records, and expected outputs |

The verified reconstruction guide needs to explain physical assembly, sensor placement and channel assignments, dependency installation, network/MQTT configuration, the order for starting both Pis and the bridge, browser startup, and shutdown. Credentials should be supplied through local configuration rather than committed to the repository.

The teammate report describes an action-specific heuristic recognizer and a separate simplified exhibition mode. The exact mode used in the five user tests still needs confirmation before relating those sessions to a specific recognition implementation. Manual progression must remain identified in either case.

## Reflection and next steps

Working on the utensil station showed me that reliable interaction depends on the physical object as well as the electronics and communication software. The glass-container issue was a concrete example: changing the surface underneath the salt container helped us address a detection problem without changing the intended user action.

Testing also changed how I think about a hands-free cooking interface. The system could accept input without a screen touch, yet users still depended on looking at the webpage and receiving guidance from us. Their request for a physical status object points toward an interaction that communicates acceptance and progress near the tools themselves.

My priorities for another iteration would be to investigate the utensil fault through extended operation, make connection and sensor status easier to diagnose, and test a physical feedback prototype with users. Possible forms include a light near the tool station or a separate status object; these are proposed directions, not implemented features or specific preferences confirmed by our participants. Head-command recognition also needs to accommodate more variation in movement and sensor placement.

## Credits

| Member | Contribution |
|---|---|
| **Tzu-Yao Chang** | Utensil proximity detection and communication |
| Jianing Li | Head/wearable sensing investigation, acquisition and debugging, action-event integration, and system operation, as documented in the shared report |
| Aurora Jiaxin Shen | Recipe webpage, visual/audio interaction, and hand-sensor testing, as documented in the shared report |
| Team | Interaction design, integration, rehearsals, and facilitated testing |


