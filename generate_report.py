"""Generate PDF report for Task 2: Hazelcast."""

from fpdf import FPDF
import os

BASE = os.path.dirname(os.path.abspath(__file__))
SS = os.path.join(BASE, "screenshots")


class Report(FPDF):
    def header(self):
        if self.page_no() > 1:
            self.set_font("Helvetica", "I", 9)
            self.set_text_color(150, 150, 150)
            self.cell(0, 7, "Hazelcast - Distributed Map & Queue", align="R")
            self.ln(8)

    def footer(self):
        self.set_y(-15)
        self.set_font("Helvetica", "I", 8)
        self.set_text_color(128, 128, 128)
        self.cell(0, 10, f"{self.page_no()}/{{nb}}", align="C")

    def heading(self, text, size=16):
        self.set_font("Helvetica", "B", size)
        self.set_text_color(0, 0, 0)
        self.multi_cell(0, size * 0.6, text)
        self.ln(3)

    def subheading(self, text):
        self.set_font("Helvetica", "B", 12)
        self.set_text_color(50, 50, 50)
        self.cell(0, 8, text, new_x="LMARGIN", new_y="NEXT")
        self.ln(1)

    def text(self, txt):
        self.set_font("Helvetica", "", 11)
        self.set_text_color(0, 0, 0)
        self.multi_cell(0, 5.5, txt)
        self.ln(2)

    def code(self, code, title=None):
        """Render code block that splits across pages."""
        if title:
            self.set_font("Helvetica", "I", 9)
            self.set_text_color(100, 100, 100)
            self.cell(0, 5, title, new_x="LMARGIN", new_y="NEXT")
            self.ln(1)
        self.set_fill_color(245, 245, 245)
        self.set_font("Courier", "", 7)
        self.set_text_color(30, 30, 30)
        line_h = 3.5
        lines = code.strip().split("\n")
        for line in lines:
            if self.get_y() + line_h > self.h - self.b_margin:
                self.add_page()
                self.set_fill_color(245, 245, 245)
                self.set_font("Courier", "", 7)
                self.set_text_color(30, 30, 30)
            if len(line) > 120:
                line = line[:117] + "..."
            self.cell(0, line_h, "  " + line, new_x="LMARGIN", new_y="NEXT", fill=True)
        self.ln(3)

    def screenshot(self, name, caption=""):
        path = os.path.join(SS, name)
        if not os.path.exists(path):
            return
        if self.get_y() > self.h - 60:
            self.add_page()
        w = self.w - self.l_margin - self.r_margin
        self.image(path, x=self.l_margin, w=w)
        if caption:
            self.set_font("Helvetica", "I", 8)
            self.set_text_color(120, 120, 120)
            self.cell(0, 5, caption, new_x="LMARGIN", new_y="NEXT", align="C")
        self.ln(3)


def read_file(name):
    with open(os.path.join(BASE, name)) as f:
        return f.read()


def main():
    pdf = Report()
    pdf.alias_nb_pages()
    pdf.set_auto_page_break(auto=True, margin=18)

    # ==================== TITLE PAGE ====================
    pdf.add_page()
    pdf.ln(40)
    pdf.set_font("Helvetica", "B", 24)
    pdf.set_text_color(0, 0, 0)
    pdf.cell(0, 12, "Lab Report #2", align="C", new_x="LMARGIN", new_y="NEXT")
    pdf.ln(6)
    pdf.set_font("Helvetica", "", 16)
    pdf.cell(0, 10, "Hazelcast: Distributed Map & Bounded Queue", align="C", new_x="LMARGIN", new_y="NEXT")
    pdf.ln(4)
    pdf.set_font("Helvetica", "", 13)
    pdf.cell(0, 8, "Deployment and work with distributed in-memory data structures", align="C", new_x="LMARGIN", new_y="NEXT")
    pdf.ln(20)
    pdf.set_font("Helvetica", "", 12)
    pdf.cell(0, 7, "Completed by: Yuliana Hrynda", align="C", new_x="LMARGIN", new_y="NEXT")
    pdf.ln(8)
    pdf.set_font("Helvetica", "", 11)
    pdf.set_text_color(80, 80, 80)
    pdf.cell(0, 7, "Technologies: Python 3.10, hazelcast-python-client 5.3, Docker Compose", align="C", new_x="LMARGIN", new_y="NEXT")
    pdf.cell(0, 7, "Hazelcast 5.3, Management Center 5.3", align="C", new_x="LMARGIN", new_y="NEXT")

    # ==================== TASK 1-2 ====================
    pdf.add_page()
    pdf.heading("Tasks 1-2: Installation and Hazelcast Cluster Startup")
    pdf.text(
        "For this lab assignment, a Hazelcast cluster with 3 nodes was deployed using "
        "Docker Compose. Each node uses the hazelcast/hazelcast:5.3 image. "
        "Nodes discover each other through the TCP-IP join mechanism, using Docker network "
        "hostnames. Additionally, the Management Center was deployed for cluster monitoring."
    )
    pdf.text(
        "The Python client connects to the cluster via ports 5701-5703 with the parameter "
        "smart_routing=False, so that it does not attempt to connect to internal Docker addresses."
    )

    pdf.subheading("docker-compose.yml")
    pdf.code(read_file("docker-compose.yml"))

    pdf.subheading("config/hazelcast.xml")
    pdf.code(read_file("config/hazelcast.xml"))

    pdf.subheading("hz_client.py")
    pdf.code(read_file("hz_client.py"))

    pdf.subheading("Result: cluster with 3 active nodes")
    pdf.screenshot("01b_cluster_clean.png", "Fig. 1: Management Center - cluster 'dev', 3/3 members, State: ACTIVE")

    # ==================== TASK 3 ====================
    pdf.add_page()
    pdf.heading("Task 3: Distributed Map")
    pdf.text(
        "A Distributed Map named 'my-distributed-map' was created and 1001 entries were written "
        "(keys from '0' to '1000', values 'value-0' .. 'value-1000'). "
        "Hazelcast automatically distributes entries across 3 nodes using consistent hashing."
    )

    pdf.subheading("Code: task3_distributed_map.py")
    pdf.code(read_file("task3_distributed_map.py"))

    pdf.subheading("Code: task3_verify_data.py")
    pdf.code(read_file("task3_verify_data.py"))

    pdf.subheading("Result of writing 1001 values")
    pdf.screenshot("02_task3_write.png", "Fig. 2: Writing 1001 entries to Distributed Map in 0.33s")

    pdf.subheading("Key distribution across nodes (Management Center)")
    pdf.screenshot("03_task3_maps.png",
                   "Fig. 3: Maps - my-distributed-map (1001 entries, 132.73 kB)")
    pdf.text(
        "As we can see in the Management Center, the map 'my-distributed-map' contains 1001 entries. "
        "Entry Memory and Backup Memory are approximately equal, which confirms that each "
        "entry has one backup copy (backup-count=1 by default)."
    )

    # --- Node failure tests ---
    pdf.subheading("Test 1: Shutting down one node")
    pdf.text("Command: docker stop hazelcast-node3")
    pdf.screenshot("04_task3_stop1.png", "Fig. 4: After shutting down 1 node - NO data loss")
    pdf.text(
        "Result: Map size = 1001 (expected: 1001). All entries are intact. "
        "When one of three nodes is shut down, no data is lost because each "
        "partition has a backup on another node."
    )

    pdf.subheading("Test 2: Shutting down two nodes sequentially")
    pdf.text("Commands: docker stop hazelcast-node2 && sleep 15 && docker stop hazelcast-node3")
    pdf.screenshot("05_task3_stop2seq.png", "Fig. 5: After sequential shutdown of 2 nodes - data LOSS")
    pdf.text(
        "Result: Map size = 654 (expected: 1001). 347 keys were lost. "
        "When two nodes are shut down sequentially, data loss occurs because "
        "the rebalancing did not have time to complete between the stops."
    )

    pdf.subheading("Test 3: Simultaneous crash of two nodes (kill -9)")
    pdf.text("Command: docker kill hazelcast-node2 hazelcast-node3")
    pdf.screenshot("06_task3_kill2.png", "Fig. 6: After simultaneous kill of two nodes - data LOSS")
    pdf.text(
        "Result: Map size = 654 (expected: 1001). 347 keys were lost (~35%). "
        "When two nodes crash simultaneously, the partitions whose primary and backup "
        "were both located on those two nodes are lost."
    )

    pdf.subheading("Will data loss occur? How to prevent it?")
    pdf.text(
        "Data loss occurred when 2 out of 3 nodes were shut down. By default "
        "backup-count=1, which means each partition has only one backup copy. "
        "For a cluster with 3 nodes, some partitions may have their primary on one node "
        "and backup on another. When both of these nodes are shut down simultaneously, "
        "the data is lost.\n\n"
        "SOLUTION: Set backup-count=2. In this case, each partition will have "
        "2 backup copies, and with 3 nodes each node will hold a copy of every partition. "
        "This guarantees data preservation even when 2 out of 3 nodes are lost."
    )

    # ==================== TASK 4 ====================
    pdf.add_page()
    pdf.heading("Task 4: Distributed Map without Locks")
    pdf.text(
        "We launch 3 clients, each performing an increment of the same key "
        "10,000 times without any locking. A simple cycle is used: get -> increment -> put. "
        "The expected result is 30,000, but due to race conditions it will be significantly lower."
    )

    pdf.subheading("Key code section (task4_no_locks.py)")
    pdf.code("""# Each worker performs 10000 increments without locks
def increment_worker(worker_id, results):
    client = create_client()
    dmap = client.get_map("no-lock-map").blocking()
    for k in range(10_000):
        value = dmap.get("key")    # read
        value += 1                  # increment locally
        dmap.put("key", value)     # write back
    client.shutdown()

# Launch 3 workers concurrently
map.put("key", 0)
for i in range(3):
    Thread(target=increment_worker, args=(i, results)).start()""")

    pdf.subheading("Result")
    pdf.screenshot("07_task4.png", "Fig. 7: Increment without locks - data loss")
    pdf.text(
        "Expected value: 30000. Actual: 13442. Lost: 16558 operations (55%). "
        "Time: 6.66s. Without locks, the get-increment-put operation is not atomic: two "
        "clients read the same value, both increment it, and both write "
        "value+1 instead of value+2. This is the classic 'lost update' problem."
    )

    # ==================== TASK 5 ====================
    pdf.heading("Task 5: Pessimistic Locking")
    pdf.text(
        "The same increment, but using pessimistic locking: "
        "before each get-put operation, the client calls map.lock('key'), "
        "and after - map.unlock('key'). This guarantees that only one client "
        "can read/write the value at any given time."
    )

    pdf.subheading("Key code section (task5_pessimistic_lock.py)")
    pdf.code("""def increment_worker(worker_id, results):
    client = create_client()
    dmap = client.get_map("pessimistic-map").blocking()
    for k in range(10_000):
        dmap.lock("key")           # acquire the lock
        try:
            value = dmap.get("key")
            value += 1
            dmap.put("key", value)
        finally:
            dmap.unlock("key")     # release the lock
    client.shutdown()""")

    pdf.subheading("Result")
    pdf.screenshot("08_task5.png", "Fig. 8: Increment with pessimistic locking")
    pdf.text(
        "Expected: 30000. Actual: 30000. Lost: 0. Time: 16.70s. "
        "Pessimistic locking guarantees the correct result, but runs slower "
        "due to lock contention - clients have to wait while another one holds the lock."
    )

    # ==================== TASK 6 ====================
    pdf.add_page()
    pdf.heading("Task 6: Optimistic Locking (CAS)")
    pdf.text(
        "The same increment, but using optimistic locking via the "
        "replace_if_same() operation (Compare-And-Swap). The client reads the current value, "
        "computes the new one, and attempts to replace it only if the value has not changed. "
        "If another client managed to change it first - it retries."
    )

    pdf.subheading("Key code section (task6_optimistic_lock.py)")
    pdf.code("""def increment_worker(worker_id, results):
    client = create_client()
    dmap = client.get_map("optimistic-map").blocking()
    for k in range(10_000):
        while True:
            old_value = dmap.get("key")
            new_value = old_value + 1
            # CAS: replace only if the value has not changed
            if dmap.replace_if_same("key", old_value, new_value):
                break  # success
            # otherwise - retry
    client.shutdown()""")

    pdf.subheading("Result")
    pdf.screenshot("09_task6.png", "Fig. 9: Increment with optimistic locking (CAS)")
    pdf.text(
        "Expected: 30000. Actual: 30000. Lost: 0. Time: 14.24s. "
        "Optimistic locking also yields the correct result. It works faster than "
        "pessimistic locking because it does not block the thread, but simply retries on conflict."
    )

    # ==================== TASK 7 ====================
    pdf.add_page()
    pdf.heading("Task 7: Comparison of All Approaches")
    pdf.text(
        "All three approaches were run sequentially in a single script for an objective "
        "comparison. 3 clients, 10,000 increments each, expected = 30,000."
    )

    pdf.subheading("Result")
    pdf.screenshot("10_task7.png", "Fig. 10: Comparison table of all approaches")

    pdf.text(
        "Results table:\n\n"
        "  Approach                  Final Value   Lost     Time\n"
        "  No Locks                    13439      16561    6.41s\n"
        "  Pessimistic (lock)          30000          0   16.10s\n"
        "  Optimistic (CAS)            30000          0   13.87s"
    )

    pdf.subheading("Conclusions")
    pdf.text(
        "1) Without locks: 55% of data was lost. The read-modify-write operation is not atomic, "
        "which leads to race conditions.\n\n"
        "2) Pessimistic locking: exact result (30000), but the slowest approach "
        "(16.10s) because clients have to wait for the lock.\n\n"
        "3) Optimistic locking (CAS): exact result (30000) and 14% faster than "
        "pessimistic (13.87s vs 16.10s). Instead of blocking, it uses retry "
        "on conflict, which is more efficient at moderate contention levels.\n\n"
        "4) The optimistic approach was faster by 2.23s. It is the better choice "
        "when the contention level is moderate and operations are short."
    )

    # ==================== TASK 8 ====================
    pdf.add_page()
    pdf.heading("Task 8: Bounded Queue")
    pdf.text(
        "A Bounded Queue with a maximum capacity of 10 elements was configured "
        "(max-size=10 in hazelcast.xml). Two tests were run:"
    )
    pdf.text(
        "a) 1 producer writes values 1..100, 2 consumers read from the queue.\n"
        "b) The queue is full, no consumers present - testing write behavior."
    )

    pdf.subheading("Key code section (task8_bounded_queue.py)")
    pdf.code("""# Producer - writes 1..100 to the queue
def producer():
    client = create_client()
    queue = client.get_queue("bounded-queue").blocking()
    for i in range(1, 101):
        queue.put(i)  # blocks if the queue is full

# Consumer - reads from the queue
def consumer(consumer_id, consumed_values, stop_event):
    client = create_client()
    queue = client.get_queue("bounded-queue").blocking()
    while not stop_event.is_set():
        value = queue.poll(2)  # wait 2 seconds
        if value is not None:
            consumed_values.append((consumer_id, value))

# Configuration in hazelcast.xml:
# <queue name="bounded-queue">
#     <max-size>10</max-size>
# </queue>""")

    pdf.subheading("Result")
    pdf.screenshot("11_task8.png", "Fig. 11: Bounded Queue - results of 8a and 8b")

    pdf.text(
        "Task 8a: Consumer-0 received 49 values, Consumer-1 received 51 values. "
        "Total: 100 values. All 100 messages were consumed, no duplicates. "
        "Each message is consumed by exactly one consumer - this is the "
        "'competing consumers' pattern, where two consumers compete for the next element."
    )
    pdf.text(
        "Task 8b: When the queue is full (10 elements) and there are no consumers:\n"
        "- offer(11) with 3s timeout: blocked for 3.88s, returns False\n"
        "- offer(12) without timeout: immediately returns False\n"
        "- put() blocks indefinitely until space becomes available\n\n"
        "This backpressure mechanism prevents memory overflow and signals "
        "the producer to slow down."
    )

    # ==================== SAVE ====================
    out = os.path.join(BASE, "report.pdf")
    pdf.output(out)
    print(f"Report saved: {out}")


if __name__ == "__main__":
    main()
