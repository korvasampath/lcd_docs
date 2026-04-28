# LCD Controller IP — Micro-Architecture Document
## Table of Contents (Master Plan)
**Document:** lcd_controller_mad.docx
**Version:** Rev 1.0
**Date:** 2026-04-28
**Status:** Final ToC — approved for gen_mad.py

---

## Front Matter
- Cover Page
- List of Figures
- List of Tables
- Table of Contents

---

## Sections

### 1. Introduction
- 1.1 Document Purpose
- 1.2 IP Overview
- 1.3 References and Related Documents

### 2. Features

### 3. Configuration Parameters
- 3.1 Synthesis-Time Parameters
- 3.2 Parameter Dependencies

### 4. Architecture Overview
- 4.1 Top-Level Block Diagram                     ← *Figure M1*
- 4.2 Clock Domain Architecture
- 4.3 Data Path Overview
- 4.4 Control Path Overview

### 5. Functional Modes of Operation
- 5.1 Pixel Source Mode (DMA_SRC)
- 5.2 Frame Trigger Mode (TE_EN)
- 5.3 SPI Wire Mode (WIRE_SEL)
- 5.4 Frame Coverage Mode (PARTIAL_EN)
- 5.5 Buffer Management Mode (AUTO_BUF_SEL)
- 5.6 Mode Combination Table

### 6. Pin Interface Description
- 6.1 Clocks and Resets
- 6.2 APB3 Slave Interface
- 6.3 AXI4 Master Interface (DMA Fetch)
- 6.4 AXI4 Slave Interface (Pixel Push)
- 6.5 SPI Pad Outputs
- 6.6 Display Control Pads
- 6.7 Interrupt Output

### 7. Sub-Block Descriptions

#### 7.1 APB Register Block (lcd_regs_apb)
- 7.1.1 Overview
- 7.1.2 APB Protocol Behavior
- 7.1.3 Register Access Types (RW, RO, W1C, SC, WO)
- 7.1.4 PREADY and Wait States
- 7.1.5 PSLVERR Conditions

#### 7.2 DMA Engine (lcd_dma_engine)
- 7.2.1 Overview
- 7.2.2 FSM State Descriptions                    ← *Figure M2*
- 7.2.3 FSM Transition Table
- 7.2.4 AXI4 Burst Parameters
- 7.2.5 Address Computation
- 7.2.6 Backpressure Handling
- 7.2.7 FRAME_DONE Generation
- 7.2.8 Error Handling (AXI_ERR)
- 7.2.9 Corner Cases
- 7.2.10 Port List

#### 7.3 Ping-Pong Line Buffer (lcd_pp_ctrl)
- 7.3.1 Overview
- 7.3.2 SRAM Configuration
- 7.3.3 Per-Buffer State Machine                  ← *Figure M3*
- 7.3.4 HW Auto-Swap Logic
- 7.3.5 SW Mode Operation
- 7.3.6 Byte Unpacker (32-bit → 4 bytes)
- 7.3.7 Backpressure (wr_busy_o)
- 7.3.8 BUF_FLUSH Operation
- 7.3.9 Corner Cases
- 7.3.10 Port List

#### 7.4 AXI4 Slave — Pixel Push (lcd_axi_slave)
- 7.4.1 Overview
- 7.4.2 FSM State Descriptions
- 7.4.3 Supported Burst Types (INCR, FIXED, WRAP)
- 7.4.4 One-Beat Write Buffer
- 7.4.5 Error Response (SLVERR)
- 7.4.6 Corner Cases
- 7.4.7 Port List

#### 7.5 Command FIFO (lcd_cmd_fifo)
- 7.5.1 Overview
- 7.5.2 Entry Format (64-bit, 2 APB writes per command)
- 7.5.3 CDC Architecture (apb_clk → sys_clk)
- 7.5.4 Byte Unpacker (64-bit → byte stream)
- 7.5.5 FIFO Full / Half-Empty Flags
- 7.5.6 Corner Cases
- 7.5.7 Port List

#### 7.6 Priority MUX and TX FIFO (lcd_async_fifo_ctrl)
- 7.6.1 Overview
- 7.6.2 Priority MUX Logic
- 7.6.3 FORCE_CMD / Pixel Abort Flow
- 7.6.4 TX Async FIFO Specification
- 7.6.5 Signal Constraints
- 7.6.6 Corner Cases
- 7.6.7 Port List

#### 7.7 SPI Engine (lcd_spi_engine)
- 7.7.1 Overview
- 7.7.2 FSM State Descriptions                    ← *Figure M4*
- 7.7.3 FSM Transition Table
- 7.7.4 4-Wire Mode (WIRE_SEL=0)
- 7.7.5 3-Wire Mode (WIRE_SEL=1)
- 7.7.6 Inter-Byte Behavior
- 7.7.7 FWFT FIFO Drain Model
- 7.7.8 GC9306X Pause vs Break
- 7.7.9 TIMING_BYPASS Mode
- 7.7.10 Corner Cases
- 7.7.11 PD Action Items (TBD)
- 7.7.12 Port List

#### 7.8 TE Synchronizer (lcd_te_sync)
- 7.8.1 Overview
- 7.8.2 Signal Chain Diagram                      ← *Figure M5*
- 7.8.3 2-FF Metastability Sync
- 7.8.4 Glitch Filter
- 7.8.5 Edge Detector
- 7.8.6 Timeout Counter
- 7.8.7 Bresenham FPS Divider
- 7.8.8 Configuration Validator
- 7.8.9 Corner Cases
- 7.8.10 Port List

#### 7.9 RESX Controller (lcd_resx_ctrl)
- 7.9.1 Overview
- 7.9.2 FSM State Descriptions                    ← *Figure M6*
- 7.9.3 Trigger and Gating
- 7.9.4 SOFT_RST Gating
- 7.9.5 Configuration Validation
- 7.9.6 GC9306X Timing Compliance
- 7.9.7 Corner Cases
- 7.9.8 Port List

#### 7.10 IRQ Controller (lcd_irq_ctrl)
- 7.10.1 Overview
- 7.10.2 W1C Mechanism
- 7.10.3 IRQ Source Table
- 7.10.4 Live Status Bits
- 7.10.5 LCD_RAW_STATUS (Debug Register)
- 7.10.6 SOFT_RST Behavior
- 7.10.7 SW ISR Priority Order
- 7.10.8 Corner Cases
- 7.10.9 Port List

### 8. CDC Architecture
- 8.1 Clock Domain Summary
- 8.2 Level Signal Crossings
- 8.3 Pulse Signal Crossings (Toggle Synchronizer)
- 8.4 Multi-Bit Data Crossings (Async FIFO)
- 8.5 Multi-Bit Config Fields (False Path Rule)
- 8.6 CDC Module Summary Table
- 8.7 CDC Sign-Off Constraints (TCL)

### 9. Reset Architecture
- 9.1 Reset Signals and Domains
- 9.2 sys_rst_n — Hard Reset Behavior
- 9.3 SOFT_RST — Soft Reset Behavior
- 9.4 PRESETn — APB Reset
- 9.5 spi_rst_n — SPI Domain Reset
- 9.6 Reset Sequencing Recommendations

### 10. Initialization Sequence
- 10.1 Overview (power-on to first frame)
- 10.2 Step 1 — Assert and Release Resets
- 10.3 Step 2 — Configure SPI (LCD_SPI_CFG)
- 10.4 Step 3 — Hardware Reset GC9306X (RESX)
- 10.5 Step 4 — GC9306X Software Initialization (SLPOUT + 120 ms)
- 10.6 Step 5 — Configure Frame Buffer and Stride
- 10.7 Step 6 — Configure TE (if TE_EN=1)
- 10.8 Step 7 — Send CASET / PASET / RAMWR via CMD FIFO
- 10.9 Step 8 — Enable DMA and Trigger First Frame
- 10.10 Step 9 — Enable Interrupts (LCD_IRQ_EN)
- 10.11 Initialization Register Sequence Table

### 11. Transaction Flows
- 11.1 Hardware Reset Sequence (RESX)
- 11.2 Software Command Write (Polling)
- 11.3 Autonomous Frame Transfer (DMA + TE)
- 11.4 Ping-Pong Double Buffer (Tearing-Free)
- 11.5 Partial Update (Y-Range Only)
- 11.6 AXI Slave Pixel Push

### 12. SPI Timing Specification
- 12.1 4-Wire Timing Waveform                     ← *Figure W1*
- 12.2 D/C Change Sequence                        ← *Figure W2*
- 12.3 RESX Pulse Waveform                        ← *Figure W3*
- 12.4 TE Synchronization Waveform                ← *Figure W4*
- 12.5 Timing Parameter Table
- 12.6 GC9306X Timing Compliance Summary

### 13. Register Reference
- 13.1  Register Address Map (all 23 registers)
- 13.2  LCD_CTRL             (0x00)
- 13.3  LCD_STATUS           (0x04)
- 13.4  LCD_IRQ_EN           (0x08)
- 13.5  LCD_FB0_ADDR         (0x0C)
- 13.6  LCD_FB1_ADDR         (0x10)
- 13.7  LCD_STRIDE           (0x14)
- 13.8  LCD_PU_Y             (0x1C)
- 13.9  LCD_SPI_CFG          (0x20)
- 13.10 LCD_TE_CFG           (0x24)
- 13.11 LCD_RESX_CFG0        (0x28)
- 13.12 LCD_RESX_CFG1        (0x2C)
- 13.13 LCD_CMD_FIFO         (0x30)
- 13.14 LCD_CMD_STATUS       (0x34)
- 13.15 LCD_ERR_ADDR         (0x38)
- 13.16 LCD_VERSION          (0x3C)
- 13.17 LCD_INFO             (0x40)
- 13.18 LCD_FRAME_CTRL       (0x44)
- 13.19 LCD_LINEBUF_STATUS   (0x48)
- 13.20 LCD_SLAVE_BUFA_ADDR  (0x4C)
- 13.21 LCD_SLAVE_BUFB_ADDR  (0x50)
- 13.22 LCD_SLAVE_INFO       (0x54)
- 13.23 LCD_TE_TIMEOUT       (0x58)
- 13.24 LCD_RAW_STATUS       (0x5C)

### 14. Pixel Format Reference
- 14.1 RGB565 Bit Layout
- 14.2 AXI Word to Pixel Mapping
- 14.3 SPI TX Byte Order (BYTE_SWAP=0 and BYTE_SWAP=1)

### 15. Memory Bandwidth and Performance
- 15.1 Frame Parameters (QVGA RGB565)
- 15.2 FPS vs AXI Bandwidth Table
- 15.3 DMA vs SPI Rate Analysis
- 15.4 FIFO_UNDERRUN Conditions

### 16. Design and Integration Constraints
- 16.1 AXI Interface Constraints
- 16.2 Clock and Reset Constraints
- 16.3 Register Programming Constraints
- 16.4 Software Rules and Restrictions
- 16.5 Unsupported Configurations

### 17. Technology-Dependent Elements
- 17.1 Overview
- 17.2 ICG Cell (SCK Gating — lcd_spi_engine)
- 17.3 SRAM Macros (Ping-Pong Buffer Banks A and B)
- 17.4 SRAM / Register-File (CMD FIFO Storage)
- 17.5 RESX Pad Cell (Open-Drain vs Push-Pull)
- 17.6 Substitution Checklist

### 18. Debug and Diagnostics
- 18.1 LCD_RAW_STATUS — Live Polling Without IRQ
- 18.2 TIMING_BYPASS Mode (SPI Bring-Up)
- 18.3 FIFO_FLUSH — Error Recovery Without SOFT_RST
- 18.4 IRQ Triage Guide
- 18.5 Common Failure Signatures and Root Causes

### 19. Interrupt Service Routine (ISR) Guide
- 19.1 ISR Entry Flow
- 19.2 Fatal Error Handling (Bits [14:8])
- 19.3 Warning Handling (Bits [7:5])
- 19.4 Completion Handling (Bits [4:0])
- 19.5 Config Error Handling (Bits [15:13])
- 19.6 ISR Flow Diagram
- 19.7 Frame Restart Procedure After Abort

### 20. Known Limitations and TBD Items
- 20.1 Silicon-Critical PD Action Items
- 20.2 Deferred Features
- 20.3 Software Responsibilities (No HW Guard)

### 21. Glossary and Acronyms

### 22. Revision History

---

## Image Slots Summary

| Slot | File | Section | Content |
|------|------|---------|---------|
| M1 | `top_block.png` | 4.1 | Top-level block diagram — all sub-blocks, three clock domains |
| M2 | `dma_fsm.png` | 7.2.2 | DMA Engine FSM — 5 states |
| M3 | `pp_fsm.png` | 7.3.3 | Ping-Pong Buffer FSM — 4 states per buffer |
| M4 | `spi_fsm.png` | 7.7.2 | SPI Engine FSM — 8 states |
| M5 | `te_chain.png` | 7.8.2 | TE Sync signal chain |
| M6 | `resx_fsm.png` | 7.9.2 | RESX Controller FSM — 3 states |
| W1 | `spi_wave.png` | 12.1 | SPI 4-wire timing waveform |
| W2 | `dc_change_wave.png` | 12.2 | D/C change sequence waveform |
| W3 | `resx_wave.png` | 12.3 | RESX pulse waveform |
| W4 | `te_wave.png` | 12.4 | TE synchronization waveform |

---

## Verification Checklist

### Content Sources — All Verified Against RTL
| Item | Source | Status |
|------|--------|--------|
| All 23 register addresses | `lcd_reg_addr.svh` | ✓ Verified |
| All register bit positions | `lcd_regs_apb.sv` | ✓ Verified |
| All reset values | `lcd_reg_rstval.svh` | ✓ Verified |
| Top-level port list (50 signals) | `lcd_ctrl_top.sv` | ✓ Verified |
| AXI slave FSM | `lcd_axi_slave.sv` | ✓ Verified |
| DMA engine FSM | `note_dma_engine.md` | ✓ Verified |
| SPI engine FSM | `note_spi_engine.md` | ✓ Verified |
| Ping-pong FSM | `note_pingpong_buffer.md` | ✓ Verified |
| RESX controller FSM | `note_resx_ctrl.md` | ✓ Verified |
| TE sync pipeline | `note_te_sync.md` | ✓ Verified |
| IRQ controller | `note_irq_ctrl.md` | ✓ Verified |
| CMD FIFO | `note_cmd_fifo.md` | ✓ Verified |
| Priority MUX | `note_async_fifo_ctrl.md` | ✓ Verified |
| CDC architecture | `note_cdc.md` | ✓ Verified |
| Integration/top-level | `note_lcd_ctrl_top.md` | ✓ Verified |

### Known Corrections Applied
| Item | Old (stale) | New (correct) | Source |
|------|-------------|---------------|--------|
| LCD_PU_Y address | 0x18 | **0x1C** | `lcd_reg_addr.svh` |
| LCD_PU_X register | Mentioned in old notes | **Does not exist** | `lcd_reg_addr.svh` |
| Partial update | X+Y range | **Y-range only** | RTL confirmed |
| line_words_i | "Derive from PU_X" | **Fixed at LINE_WORDS** | RTL confirmed |

### TBD Items (document with TBD — do not fabricate)
- MOSI negedge output FF — PD team action item
- SCK ICG library cell name — PDK dependent
- SRAM macro name — PDK dependent
- CMD FIFO storage implementation — TBD
- RESX pad cell type — TBD with PD
- SDC output constraints — TBD at synthesis
- WR_TIMEOUT in lcd_axi_slave — specified, not yet in RTL
- Reset sequencing — sys_rst_n / PRESETn / spi_rst_n order undefined
- 4KB AXI boundary — no HW guard, SW responsibility
