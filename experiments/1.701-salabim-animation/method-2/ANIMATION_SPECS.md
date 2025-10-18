# M/M/1 Queue Animation - Visual Design Specification
**Experiment:** 1.701
**Method:** 2 (Specification-Driven)
**Version:** 1.0
**Date:** 2025-10-18

---

## 1. OVERVIEW

### 1.1 Purpose
Create an animated visualization of an M/M/1 queueing system showing customer arrivals, queue dynamics, and service processing in real-time.

### 1.2 Animation Objectives
- Provide intuitive visual understanding of queue behavior
- Display real-time statistics overlay
- Show smooth customer flow: arrival → queue → service → departure
- Maintain visual clarity even with fluctuating queue lengths
- Support animation speed control

---

## 2. SCREEN LAYOUT DESIGN

### 2.1 Canvas Dimensions
- **Width:** 1400 pixels
- **Height:** 800 pixels
- **Background:** Light gray (#F5F5F5)

### 2.2 Visual Zones

```
┌─────────────────────────────────────────────────────────────────┐
│  TITLE AREA (Top 80px)                                          │
│  "M/M/1 Queue Animation"                                        │
├─────────────────────────────────────────────────────────────────┤
│                                                                 │
│  ARRIVAL                                                        │
│   ZONE        QUEUE ZONE              SERVICE ZONE   DEPARTURE  │
│  (100px)      (600px wide)            (200px)        ZONE       │
│   [→]         ┌──────────────┐        ┌────────┐    [→]       │
│               │ □ □ □ □ □ □  │   →    │ Server │              │
│               │              │        │   □    │              │
│               └──────────────┘        └────────┘              │
│                                                                 │
│  STATISTICS PANEL (Bottom 200px)                               │
│  ┌────────────┬────────────┬────────────┬──────────────┐      │
│  │ Arrivals   │ In Queue   │ In Service │ Utilization  │      │
│  │   N/A      │    N/A     │    N/A     │    N/A       │      │
│  ├────────────┼────────────┼────────────┼──────────────┤      │
│  │ Avg Queue  │ Avg Wait   │ λ (arr/m)  │ μ (serv/m)   │      │
│  │   N/A      │    N/A     │   0.80     │   1.00       │      │
│  └────────────┴────────────┴────────────┴──────────────┘      │
└─────────────────────────────────────────────────────────────────┘
```

### 2.3 Zone Coordinates (Y-axis from top)

| Zone | X-Start | X-End | Y-Start | Y-End | Purpose |
|------|---------|-------|---------|-------|---------|
| Title | 0 | 1400 | 0 | 80 | Header text |
| Arrival | 50 | 150 | 250 | 350 | Entry point visualization |
| Queue | 200 | 800 | 200 | 400 | Customer queue display |
| Server | 850 | 1050 | 200 | 400 | Service station |
| Departure | 1100 | 1300 | 250 | 350 | Exit point |
| Statistics | 100 | 1300 | 550 | 750 | Live stats panel |

---

## 3. VISUAL ELEMENT SPECIFICATIONS

### 3.1 Customer Representation
- **Shape:** Circle
- **Diameter:** 30 pixels
- **Fill Color:** Sky blue (#4A90E2)
- **Border:** 2px solid dark blue (#2E5C8A)
- **Label:** Customer ID (white text, centered)
- **Font Size:** 10pt

### 3.2 Queue Display
- **Type:** Horizontal queue (left to right)
- **Container:**
  - Rectangle: 600px wide × 150px tall
  - Border: 2px dashed gray (#999999)
  - Fill: White (#FFFFFF)
  - Corner radius: 5px
- **Queue Positioning:**
  - Customers align horizontally
  - Spacing: 40px between centers
  - First position: X=220, Y=275
  - Subsequent positions: X = 220 + (index × 40)
- **Max visible:** 14 customers (overflow handled by scrolling/scaling)

### 3.3 Server Representation
- **Shape:** Rectangle
- **Dimensions:** 150px wide × 120px tall
- **Fill Color:** Light green (#90EE90) when idle
- **Active Color:** Orange (#FFA500) when serving
- **Border:** 3px solid dark green (#228B22)
- **Label:** "SERVER" (top), customer ID when active (center)
- **Position:** X=900, Y=250

### 3.4 Arrival Zone
- **Shape:** Arrow icon pointing right
- **Size:** 60px × 60px
- **Color:** Green (#4CAF50)
- **Label:** "ARRIVALS" (below arrow)
- **Position:** X=75, Y=275

### 3.5 Departure Zone
- **Shape:** Arrow icon pointing right
- **Size:** 60px × 60px
- **Color:** Red (#F44336)
- **Label:** "DEPARTURES" (below arrow)
- **Position:** X=1150, Y=275

### 3.6 Title Text
- **Content:** "M/M/1 Queue Animation"
- **Font:** Bold, 28pt, Sans-serif
- **Color:** Dark gray (#333333)
- **Position:** Centered horizontally, Y=40

### 3.7 Statistics Panel

#### 3.7.1 Layout
- 8 metric boxes in 2 rows × 4 columns grid
- Box size: 250px wide × 75px tall
- Spacing: 20px between boxes
- Background: White with light border

#### 3.7.2 Metric Boxes Format
Each box contains:
- **Label:** (top, 12pt, gray #666666)
- **Value:** (center, 20pt bold, blue #2E5C8A)
- **Update:** Real-time (every simulation step)

#### 3.7.3 Metrics Displayed

**Row 1:**
1. **Total Arrivals** - Count of customers entered
2. **In Queue** - Current queue length
3. **In Service** - Binary (0 or 1)
4. **Utilization** - Percentage (0-100%)

**Row 2:**
5. **Avg Queue Length** - Time-weighted average
6. **Avg Wait Time** - Minutes (1 decimal)
7. **λ (Arrival Rate)** - customers/minute
8. **μ (Service Rate)** - customers/minute

---

## 4. ANIMATION BEHAVIOR SPECIFICATIONS

### 4.1 Customer Arrival Sequence
1. **Spawn:** Customer appears at Arrival Zone (X=100, Y=275)
2. **Entrance Flash:** 0.3s green glow effect
3. **Move to Queue:** Linear movement over 0.5 seconds
   - From: (100, 275)
   - To: End of queue position
4. **Join Queue:** Settle into queue position with slight bounce

### 4.2 Queue Movement
1. **When customer called to service:**
   - First customer in queue moves to server
   - All remaining customers shift forward
   - Shift animation: 0.4 seconds smooth transition
2. **Visual feedback:**
   - Customer being called: brief yellow highlight
   - Queue compression animated smoothly

### 4.3 Service Process
1. **Enter Service:**
   - Customer moves from queue to server center
   - Movement duration: 0.5 seconds
   - Server color changes: green → orange
2. **Being Served:**
   - Customer visible inside server rectangle
   - Optional: subtle pulsing effect (0.8s cycle)
3. **Service Complete:**
   - Server color changes: orange → green
   - Customer moves to departure zone (0.5s)
   - Customer fades out at departure (0.3s)

### 4.4 Statistics Updates
- **Frequency:** Every 0.1 simulation seconds
- **Transition:** Smooth number increment/decrement
- **Highlight:** Flash yellow when value changes significantly (±20%)

### 4.5 Animation Speed Control
- **Default:** 1× (real-time relative to simulation)
- **Range:** 0.5× to 10×
- **Control:** Keyboard or UI slider
  - Keys: `-` (slower), `+` (faster), `r` (reset)
- **Display:** Show current speed multiplier on screen

---

## 5. ELEMENT HIERARCHY & Z-INDEX

Layer order (back to front):
1. **Background** - Canvas fill
2. **Zone Containers** - Queue box, server box
3. **Static Labels** - Title, zone labels, metric labels
4. **Queue Customers** - In waiting area
5. **Active Customer** - Being served
6. **Statistic Values** - Dynamic text
7. **Effects** - Highlights, glows (temporary)

---

## 6. INTERACTION DESIGN

### 6.1 User Controls
- **Space bar:** Pause/Resume animation
- **`+` key:** Increase speed (cap at 10×)
- **`-` key:** Decrease speed (floor at 0.5×)
- **`r` key:** Reset speed to 1×
- **`q` or ESC:** Quit animation

### 6.2 Visual Feedback
- Display control hints at bottom of screen
- Show current animation speed in top-right corner
- Pause indicator: "PAUSED" overlay when stopped

---

## 7. SALABIM IMPLEMENTATION MAPPING

### 7.1 Core Components

#### AnimateQueue
- **Usage:** Display customer queue
- **Parameters:**
  - `queue`: The salabim queue object
  - `x`: 200 (left edge)
  - `y`: 275 (vertical center)
  - `direction`: "e" (east/right)
  - `title`: "Queue"
  - `max_length`: 14

#### AnimateText
- **Usage:** Statistics display
- **Parameters per metric:**
  - `text`: Dynamic lambda returning current value
  - `x`, `y`: Per layout grid
  - `font_size`: 20 (values), 12 (labels)
  - `anchor`: "center"

#### Animate (Custom Shapes)
- **Server Rectangle:**
  - `spec`: Rectangle definition
  - `fillcolor`: Lambda based on server state
  - `linecolor`: "darkgreen"
  - `linewidth`: 3

- **Customer Circles:**
  - Created as part of Customer component
  - `spec`: Circle(30) - 30px radius
  - `fillcolor`: "#4A90E2"
  - `text`: Customer name/ID

#### AnimateSlider (Speed Control)
- **Position:** X=1100, Y=50
- **Range:** 0.5 to 10
- **Initial:** 1.0
- **Width:** 200px
- **Label:** "Speed: {value}×"

### 7.2 Animation Timing
- **Simulation Duration:** 60 minutes (configurable)
- **Frame Rate:** 30 FPS (salabim default)
- **Time Ratio:** 1 sim-second = 0.5 real-seconds at 1× speed

---

## 8. COLOR PALETTE

| Element | Color Name | Hex Code | Usage |
|---------|------------|----------|-------|
| Customer | Sky Blue | #4A90E2 | Default customer fill |
| Customer Border | Dark Blue | #2E5C8A | Customer outline |
| Server Idle | Light Green | #90EE90 | Server available |
| Server Busy | Orange | #FFA500 | Server occupied |
| Server Border | Dark Green | #228B22 | Server outline |
| Arrival Marker | Green | #4CAF50 | Entry zone |
| Departure Marker | Red | #F44336 | Exit zone |
| Background | Light Gray | #F5F5F5 | Canvas |
| Queue Container | White | #FFFFFF | Queue box fill |
| Border | Gray | #999999 | Container borders |
| Text Primary | Dark Gray | #333333 | Headers |
| Text Secondary | Medium Gray | #666666 | Labels |
| Highlight | Yellow | #FFEB3B | Attention/change |

---

## 9. CONFIGURATION PARAMETERS

### 9.1 Simulation Parameters (Defaults)
```python
LAMBDA = 0.8        # Arrival rate (customers/minute)
MU = 1.0            # Service rate (customers/minute)
DURATION = 60       # Simulation time (minutes)
RANDOM_SEED = 42    # For reproducibility
```

### 9.2 Animation Parameters
```python
ANIMATION_SPEED = 1.0       # Speed multiplier
CUSTOMER_MOVE_TIME = 0.5    # Seconds for movement
QUEUE_SHIFT_TIME = 0.4      # Seconds for queue reorganization
FLASH_DURATION = 0.3        # Seconds for highlights
CANVAS_WIDTH = 1400         # Pixels
CANVAS_HEIGHT = 800         # Pixels
```

### 9.3 Visual Parameters
```python
CUSTOMER_RADIUS = 15        # Pixels
CUSTOMER_SPACING = 40       # Pixels between centers
SERVER_WIDTH = 150          # Pixels
SERVER_HEIGHT = 120         # Pixels
QUEUE_CONTAINER_WIDTH = 600 # Pixels
STAT_BOX_WIDTH = 250        # Pixels
STAT_BOX_HEIGHT = 75        # Pixels
```

---

## 10. TECHNICAL CONSTRAINTS

### 10.1 Salabim Version
- Minimum: 23.0.0
- Target: Latest stable (24.x)

### 10.2 Python Version
- Minimum: 3.8
- Target: 3.10+

### 10.3 Dependencies
- salabim (includes Pillow, tkinter support)
- Standard library only (no additional packages)

### 10.4 Performance Targets
- Smooth animation up to 20 customers visible
- No lag with queue length < 50
- Statistics update without flicker

---

## 11. ERROR HANDLING & EDGE CASES

### 11.1 Visual Edge Cases
- **Empty Queue:** Show empty queue container with "Queue: Empty" text
- **Overflow Queue:** Scale customer size down 50% if length > 14
- **No Arrivals:** Display "Waiting for arrivals..." in queue area
- **Long Service Time:** Show timer in server box

### 11.2 Graceful Degradation
- If animation lags: Auto-reduce frame rate
- If queue too long: Switch to compact view (smaller circles)
- If window resized: Maintain aspect ratio, scale elements

---

## 12. TESTING CHECKLIST

### 12.1 Visual Tests
- [ ] Customer appears at arrival zone
- [ ] Customer moves smoothly to queue
- [ ] Queue shifts forward correctly when customer called
- [ ] Server color changes (green ↔ orange)
- [ ] Customer visible in server during service
- [ ] Customer moves to departure and fades
- [ ] Statistics update in real-time
- [ ] All labels readable and positioned correctly

### 12.2 Interaction Tests
- [ ] Pause/resume works (Space bar)
- [ ] Speed controls work (+, -, r keys)
- [ ] Speed display updates
- [ ] Quit works (q or ESC)
- [ ] Animation speed affects simulation speed

### 12.3 Simulation Tests
- [ ] λ=0.8, μ=1.0 shows stable queue
- [ ] Queue grows when λ > μ
- [ ] Queue shrinks when λ < μ
- [ ] Statistics match theoretical values (±10%)
- [ ] Runs for full 60 minutes without crash

---

## 13. SUCCESS CRITERIA

### 13.1 Functional Requirements
✓ Animation shows customer lifecycle (arrival → queue → service → departure)
✓ Real-time statistics display (8 metrics minimum)
✓ Speed control (0.5× to 10×)
✓ Configurable λ, μ, duration
✓ Clean visual layout with clear zones

### 13.2 Quality Requirements
✓ Smooth animations (no jerky movements)
✓ Readable text at all sizes
✓ Intuitive visual design
✓ No visual glitches or overlaps
✓ Professional appearance

### 13.3 Code Requirements
✓ Well-structured, modular code
✓ Clear variable names matching specs
✓ Comments for complex sections
✓ Configuration section at top
✓ < 400 lines total

---

## 14. DELIVERABLES

1. **Specification Document** (this file)
2. **Implementation File:** `mm1_queue_animation.py`
3. **Configuration File:** Optional `config.py` if needed
4. **README:** Usage instructions in method-2 folder
5. **Screenshot/Recording:** Optional visual output sample

---

## 15. REFERENCES

### 15.1 Salabim Animation API
- `AnimateQueue`: Queue visualization
- `AnimateText`: Dynamic text display
- `Animate`: Custom shapes and graphics
- `AnimateSlider`: UI controls
- `AnimateButton`: Optional buttons

### 15.2 M/M/1 Theory
- Arrival process: Poisson(λ)
- Service time: Exponential(μ)
- Expected queue length: ρ/(1-ρ) where ρ = λ/μ
- Expected wait time: 1/(μ-λ)

---

**SPECIFICATION STATUS:** APPROVED FOR IMPLEMENTATION
**Estimated Implementation Time:** 3-4 hours
**Spec Completion Time:** 45 minutes

---

*End of Animation Design Specification*
