/* STM32H723ZG ATTAM / Virtual Crystal Cognitive Substrate memory map.
 *
 * Each cognitive tier is pinned to the physical resource that gives it the
 * latency and persistence properties the architecture requires:
 *   Tier 0 (thinking)    -> DTCM      (zero-wait, CPU only)
 *   Tier 1 (experience)  -> AXI SRAM  (DMA capable)
 *   Tier 2 (knowledge)   -> Flash     (rare, append-only)
 */

MEMORY
{
    DTCM     (rwx) : ORIGIN = 0x20000000, LENGTH = 128K
    AXI_SRAM (rwx) : ORIGIN = 0x24000000, LENGTH = 512K
    FLASH    (rx)  : ORIGIN = 0x08000000, LENGTH = 1024K
}

SECTIONS
{
    .excitation_cone (NOLOAD) :
    {
        . = ALIGN(8);
        __excitation_start = .;
        KEEP(*(.excitation_center))
        KEEP(*(.excitation_intent))
        KEEP(*(.excitation_radius))
        KEEP(*(.active_nodes))
        KEEP(*(.traversal_counters))
        KEEP(*(.guardian_state))
        . = ALIGN(8);
        __excitation_end = .;
    } > DTCM

    .consolidation_buffer (NOLOAD) :
    {
        . = ALIGN(8);
        __consolidation_start = .;
        KEEP(*(.candidate_edges))
        KEEP(*(.edge_statistics))
        KEEP(*(.experience_timestamps))
        KEEP(*(.constraint_tables))
        . = ALIGN(8);
        __consolidation_end = .;
    } > AXI_SRAM

    .crystal_memory :
    {
        . = ALIGN(8);
        __crystal_start = .;
        KEEP(*(.crystal_header))
        KEEP(*(.node_table))
        KEEP(*(.edge_log))
        KEEP(*(.invariant_metadata))
        . = ALIGN(8);
        __crystal_end = .;
    } > FLASH

    __dtcm_usage = __excitation_end - __excitation_start;
    ASSERT(__dtcm_usage <= 64K, "Excitation cone exceeds DTCM budget")
}