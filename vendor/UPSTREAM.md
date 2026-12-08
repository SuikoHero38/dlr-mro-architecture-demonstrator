The two original Python modules and LICENSE are copied unchanged from
https://github.com/DLR-MO/system-health-index-framework
commit 55312c256051565a7bd585e6bcd55be5e2518c01 (MIT).
The adapter uses Health_Index and exponential_degradation directly.
The upstream full Composite/Simulation workflow is not invoked, and its
legacy pandas append calls are therefore not required.
