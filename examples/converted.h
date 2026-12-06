#include <stdint.h>

// Frequency in Hz, duration in 10 ms ticks. 0 Hz = silence.
static const uint16_t melody[][2] = {
    {392, 14},
    {587, 9},
    {0, 4},
    {494, 15},
    {740, 12},
    {0, 8},
    {554, 9},
    {831, 10},
    {659, 18},
    {0, 6},
    {988, 22},
};
