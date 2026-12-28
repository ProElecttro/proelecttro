![Purushottam Sharma • Firmware and computer architecture](./assets/board.svg)

I write firmware at **Texas Instruments** for MSPM0 microcontrollers that measure energy use. Before that, I worked on low-power USB audio at **Google** and parcel routing at **FedEx** while studying electrical engineering at **IIT Madras**.

[LinkedIn](https://www.linkedin.com/in/purushottamjairajsharma/) · [Email](mailto:purushottam001729@gmail.com) · [LeetCode](https://leetcode.com/u/letscrackit01/)

## [Memory Lab ↗](https://proelecttro.github.io/memory_allocator/)

**600 units free. A request for 500 fails. Why?** Reset the simulator, allocate blocks of `300`, `400`, and `300`, then free the first and last. Try allocating `500`. The middle block splits the free space into two gaps, and my allocator needs one continuous stretch.

[Try it in your browser](https://proelecttro.github.io/memory_allocator/) · [Read the C++ code](https://github.com/ProElecttro/memory_allocator)

## Selected projects

**[Adaptive hardware prefetcher](https://github.com/ProElecttro/hardware_data_prefetcher_adaptive_IPCP)**<br>
I tested how much faster a CPU could run by fetching data before it needed it. With **2.72 KB** of predictor storage, the design delivered up to **3.02×** the instructions per cycle on memory-intensive workloads in ChampSim.

**[Udaan](https://github.com/ProElecttro/Udaan-The-First-Responder)**<br>
For NCC India, my team at IIT Madras built a way to find a nearby first responder. The search starts locally and widens if no one answers. When several cadets respond, proximity helps decide who gets the call.

**[Cenfra](https://github.com/ProElecttro/cenfra)**<br>
At IIT Madras, I built hosting infrastructure for **60+ project teams**. Cenfra takes the same idea further with one place to manage deployments from GitHub to a Docker host, so each team can skip writing its own pipeline.

---

For fun, I make [circles draw pictures](https://github.com/ProElecttro/Fourier-Image-Drawing) and [Christmas trees spin in the terminal](./christmas/xmas.py).
