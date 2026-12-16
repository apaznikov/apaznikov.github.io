"""pubs.py: the publications as structured records, rendered in IEEE reference style by content.py.

One dict per paper. 'src' is the paper's line on the previous site, verbatim (content.pubs() builds C.PUBS from those
lines, and content.load() matches every paper to exactly one record by it); the comment above each record repeats it.
Every field is taken from that line; a field the line does not give is left out. DOIs are the ones content.PUB_LINKS
links to.

    type       'journal': A, "Title," Journal, vol., no., pp., year.   'conference': A, "Title," in Proc. X, year, pp.
               'preprint': A, "Title," preprint, year.
    container  journal or conference name, spelled out; a conference gets "Proc. " in front unless proc=False
    series     the book series a proceedings volume appeared in (with 'volume')
    pages      '223-238' or '64' (rendered pp. 223–238 / p. 64); article: an article number (Art. no.)
    ru         the paper is in Russian; status: e.g. 'accepted for publication'
Add a new paper here and its line to content.EXTRA_PUBS (or to the frozen list), in the same order.
"""

PUBS = [
    # Paznikov A., Schwarz M., Kogutenko A., Osipov Y., Mathur U. Instrumentation Optimization for Practical Dynamic Race Detection // Proceedings of the 2026 ACM SIGOPS Annual Technical Conference (ATC). – 2026. – P. 223-238. DOI: 10.1145/3828523.3857050.
    {'src': 'Paznikov A., Schwarz M., Kogutenko A., Osipov Y., Mathur U. Instrumentation Optimization for Practical '
            'Dynamic Race Detection // Proceedings of the 2026 ACM SIGOPS Annual Technical Conference (ATC). – 2026. – '
            'P. 223-238. DOI: 10.1145/3828523.3857050.',
     'type': 'conference',
     'authors': ['A. Paznikov', 'M. Schwarz', 'A. Kogutenko', 'Y. Osipov', 'U. Mathur'],
     'title': 'Instrumentation Optimization for Practical Dynamic Race Detection',
     'container': '2026 ACM SIGOPS Annual Technical Conference (ATC)',
     'pages': '223-238',
     'year': 2026,
     'doi': '10.1145/3828523.3857050'},
    # Mohammed O. T., Paznikov A. A., Gorlatch S. Accelerating Neural Network Training Process on Multi-Core Machine Using OpenMP // 2022 III International Conference on Neural Networks and Neurotechnologies (NeuroNT). – IEEE, 2022. – P. 7-11.
    {'src': 'Mohammed O. T., Paznikov A. A., Gorlatch S. Accelerating Neural Network Training Process on Multi-Core '
            'Machine Using OpenMP // 2022 III International Conference on Neural Networks and Neurotechnologies '
            '(NeuroNT). – IEEE, 2022. – P. 7-11.',
     'type': 'conference',
     'authors': ['O. T. Mohammed', 'A. A. Paznikov', 'S. Gorlatch'],
     'title': 'Accelerating Neural Network Training Process on Multi-Core Machine Using OpenMP',
     'container': '2022 III International Conference on Neural Networks and Neurotechnologies (NeuroNT)',
     'pages': '7-11',
     'publisher': 'IEEE',
     'year': 2022,
     'doi': '10.1109/neuront55429.2022.9805549'},
    # Paznikov A.A. Binomial Tree Broadcast in Remote Memory Access Model // Tomsk state university journal of control and computer science, 2024. – N. 66 – pp. 97-107 (in Russian).
    {'src': 'Paznikov A.A. Binomial Tree Broadcast in Remote Memory Access Model // Tomsk state university journal of '
            'control and computer science, 2024. – N. 66 – pp. 97-107 (in Russian).',
     'type': 'journal',
     'authors': ['A. A. Paznikov'],
     'title': 'Binomial Tree Broadcast in Remote Memory Access Model',
     'container': 'Tomsk State University Journal of Control and Computer Science',
     'number': '66',
     'pages': '97-107',
     'year': 2024,
     'ru': True,
     'doi': '10.17223/19988605/66/10'},
    # Heidari S. M., Paznikov A.A. Multipurpose Cloud-Based Compiler Based on Microservice Architecture and Container Orchestration // Symmetry. – 2022. – V. 14. – No. 9. – P. 1818.
    {'src': 'Heidari S. M., Paznikov A.A. Multipurpose Cloud-Based Compiler Based on Microservice Architecture and '
            'Container Orchestration // Symmetry. – 2022. – V. 14. – No. 9. – P. 1818.',
     'type': 'journal',
     'authors': ['S. M. Heidari', 'A. A. Paznikov'],
     'title': 'Multipurpose Cloud-Based Compiler Based on Microservice Architecture and Container Orchestration',
     'container': 'Symmetry',
     'volume': '14',
     'number': '9',
     'article': '1818',
     'year': 2022,
     'doi': '10.3390/sym14091818'},
    # Paznikov A. Distributed relaxed queue in Remote Memory Access Model // Tomsk state university journal of control and computer science, 2020. – N. 50 – pp. 97-105 (in Russian).
    {'src': 'Paznikov A. Distributed relaxed queue in Remote Memory Access Model // Tomsk state university journal of '
            'control and computer science, 2020. – N. 50 – pp. 97-105 (in Russian).',
     'type': 'journal',
     'authors': ['A. Paznikov'],
     'title': 'Distributed relaxed queue in Remote Memory Access Model',
     'container': 'Tomsk State University Journal of Control and Computer Science',
     'number': '50',
     'pages': '97-105',
     'year': 2020,
     'ru': True,
     'doi': '10.17223/19988605/50/12'},
    # Goncharenko E.A., Paznikov A. Analysis of the efficiency of atomic operations in multi-core shared-memory computer systems // Tomsk state university journal of control and computer science, 2020. – N. 51 – pp. 102-110 (in Russian).
    {'src': 'Goncharenko E.A., Paznikov A. Analysis of the efficiency of atomic operations in multi-core shared-memory '
            'computer systems // Tomsk state university journal of control and computer science, 2020. – N. 51 – pp. '
            '102-110 (in Russian).',
     'type': 'journal',
     'authors': ['E. A. Goncharenko', 'A. Paznikov'],
     'title': 'Analysis of the efficiency of atomic operations in multi-core shared-memory computer systems',
     'container': 'Tomsk State University Journal of Control and Computer Science',
     'number': '51',
     'pages': '102-110',
     'year': 2020,
     'ru': True,
     'doi': '10.17223/19988605/51/12'},
    # Paznikov A., Shichkina Y. Algorithms for Optimization of Processor and Memory Affinity for Remote Core Locking Synchronization in Multithreaded Applications // Information. – 2018. – Vol. 9 – N. 1 – pp. 1-12.
    {'src': 'Paznikov A., Shichkina Y. Algorithms for Optimization of Processor and Memory Affinity for Remote Core '
            'Locking Synchronization in Multithreaded Applications // Information. – 2018. – Vol. 9 – N. 1 – pp. 1-12.',
     'type': 'journal',
     'authors': ['A. Paznikov', 'Y. Shichkina'],
     'title': 'Algorithms for Optimization of Processor and Memory Affinity for Remote Core Locking Synchronization in '
              'Multithreaded Applications',
     'container': 'Information',
     'volume': '9',
     'number': '1',
     'pages': '1-12',
     'year': 2018,
     'doi': '10.3390/info9010021'},
    # Paznikov A. Optimization of Remote Core Locking Synchronization in Multithreaded Programs for Multicore Computer Systems // Information Technology in Industry. – 2018. – Vol. 6 – N. 2 – pp. 7-12.
    {'src': 'Paznikov A. Optimization of Remote Core Locking Synchronization in Multithreaded Programs for Multicore '
            'Computer Systems // Information Technology in Industry. – 2018. – Vol. 6 – N. 2 – pp. 7-12.',
     'type': 'journal',
     'authors': ['A. Paznikov'],
     'title': 'Optimization of Remote Core Locking Synchronization in Multithreaded Programs for Multicore Computer '
              'Systems',
     'container': 'Information Technology in Industry',
     'volume': '6',
     'number': '2',
     'pages': '7-12',
     'year': 2018},
    # Smirnov V., Omelnichenko A., Paznikov A. Thread-safe Associative Arrays Based on Transactional Memory // Proceedings of Saint Petersburg Electrotechnical University. – 2018. – Vol. 1 – pp. 12-18 (in Russian).
    {'src': 'Smirnov V., Omelnichenko A., Paznikov A. Thread-safe Associative Arrays Based on Transactional Memory // '
            'Proceedings of Saint Petersburg Electrotechnical University. – 2018. – Vol. 1 – pp. 12-18 (in Russian).',
     'type': 'journal',
     'authors': ['V. Smirnov', 'A. Omelnichenko', 'A. Paznikov'],
     'title': 'Thread-safe Associative Arrays Based on Transactional Memory',
     'container': 'Proceedings of Saint Petersburg Electrotechnical University',
     'volume': '1',
     'pages': '12-18',
     'year': 2018,
     'ru': True},
    # Zharikov V., Paznikov A. Adaptive Algorithm of Barrier Synchronization in the MPI Standard on Based on LogP Parallel Computing Model // Proceedings of Saint Petersburg Electrotechnical University. – 2018. – Vol. 4 – pp. 26-32 (in Russian).
    {'src': 'Zharikov V., Paznikov A. Adaptive Algorithm of Barrier Synchronization in the MPI Standard on Based on LogP '
            'Parallel Computing Model // Proceedings of Saint Petersburg Electrotechnical University. – 2018. – Vol. 4 – '
            'pp. 26-32 (in Russian).',
     'type': 'journal',
     'authors': ['V. Zharikov', 'A. Paznikov'],
     'title': 'Adaptive Algorithm of Barrier Synchronization in the MPI Standard on Based on LogP Parallel Computing '
              'Model',
     'container': 'Proceedings of Saint Petersburg Electrotechnical University',
     'volume': '4',
     'pages': '26-32',
     'year': 2018,
     'ru': True},
    # Anenkov A., Paznikov A. Algorithms for Optimization of Concurrent Pool Based on Diffracting Trees for Multicore Computer Systems // Tomsk state university journal of control and computer science, 2017. - No. 39. - pp. 73-84 (in Russian).
    {'src': 'Anenkov A., Paznikov A. Algorithms for Optimization of Concurrent Pool Based on Diffracting Trees for '
            'Multicore Computer Systems // Tomsk state university journal of control and computer science, 2017. - No. '
            '39. - pp. 73-84 (in Russian).',
     'type': 'journal',
     'authors': ['A. Anenkov', 'A. Paznikov'],
     'title': 'Algorithms for Optimization of Concurrent Pool Based on Diffracting Trees for Multicore Computer Systems',
     'container': 'Tomsk State University Journal of Control and Computer Science',
     'number': '39',
     'pages': '73-84',
     'year': 2017,
     'ru': True,
     'doi': '10.17223/19988605/39/10'},
    # Paznikov A. Optimization of Remote Core Locking synchronization // Tomsk state university journal of control and computer science, 2017. – N. 38 – pp. 52-58 (in Russian).
    {'src': 'Paznikov A. Optimization of Remote Core Locking synchronization // Tomsk state university journal of '
            'control and computer science, 2017. – N. 38 – pp. 52-58 (in Russian).',
     'type': 'journal',
     'authors': ['A. Paznikov'],
     'title': 'Optimization of Remote Core Locking synchronization',
     'container': 'Tomsk State University Journal of Control and Computer Science',
     'number': '38',
     'pages': '52-58',
     'year': 2017,
     'ru': True,
     'doi': '10.17223/19988605/38/8'},
    # Paznikov A., Kurnosov M., Kupriyanov M. Multilevel Algorithms of Mapping Parallel MPI-programs to Computational Clusters // Problemy informatiki. - 2015. - No. 1. - pp. 4-17 (in Russian).
    {'src': 'Paznikov A., Kurnosov M., Kupriyanov M. Multilevel Algorithms of Mapping Parallel MPI-programs to '
            'Computational Clusters // Problemy informatiki. - 2015. - No. 1. - pp. 4-17 (in Russian).',
     'type': 'journal',
     'authors': ['A. Paznikov', 'M. Kurnosov', 'M. Kupriyanov'],
     'title': 'Multilevel Algorithms of Mapping Parallel MPI-programs to Computational Clusters',
     'container': 'Problemy Informatiki',
     'number': '1',
     'pages': '4-17',
     'year': 2015,
     'ru': True},
    # Kulagin I., Paznikov A., Kurnosov M. Heuristic Algorithms of Communication Optimization in Parallel PGAS-Programs // Vestnik SibSUTIS. - 2014. - No. 3. - pp. 52-66 (in Russian).
    {'src': 'Kulagin I., Paznikov A., Kurnosov M. Heuristic Algorithms of Communication Optimization in Parallel '
            'PGAS-Programs // Vestnik SibSUTIS. - 2014. - No. 3. - pp. 52-66 (in Russian).',
     'type': 'journal',
     'authors': ['I. Kulagin', 'A. Paznikov', 'M. Kurnosov'],
     'title': 'Heuristic Algorithms of Communication Optimization in Parallel PGAS-Programs',
     'container': 'Vestnik SibSUTIS',
     'number': '3',
     'pages': '52-66',
     'year': 2014,
     'ru': True},
    # Polyakov A., Moldovanova O., Paznikov A., Kurnosov M., Mamoilenko S., Efimov A. Algorithms of Fault-tolerant Resources Management of Geographically Distributed Computer Systems // Vestnik SibSUTIS. - 2014. - No. 4. - pp. 11-29 (in Russian).
    {'src': 'Polyakov A., Moldovanova O., Paznikov A., Kurnosov M., Mamoilenko S., Efimov A. Algorithms of '
            'Fault-tolerant Resources Management of Geographically Distributed Computer Systems // Vestnik SibSUTIS. - '
            '2014. - No. 4. - pp. 11-29 (in Russian).',
     'type': 'journal',
     'authors': ['A. Polyakov', 'O. Moldovanova', 'A. Paznikov', 'M. Kurnosov', 'S. Mamoilenko', 'A. Efimov'],
     'title': 'Algorithms of Fault-tolerant Resources Management of Geographically Distributed Computer Systems',
     'container': 'Vestnik SibSUTIS',
     'number': '4',
     'pages': '11-29',
     'year': 2014,
     'ru': True},
    # Kurnosov M., Paznikov A. Heuristic Algorithms of Mapping MPI-programs onto Multicluster Computer and GRID systems // Numerical Methods and Programming. - 2013. - No. 14. - pp. 1-10 (in Russian).
    {'src': 'Kurnosov M., Paznikov A. Heuristic Algorithms of Mapping MPI-programs onto Multicluster Computer and GRID '
            'systems // Numerical Methods and Programming. - 2013. - No. 14. - pp. 1-10 (in Russian).',
     'type': 'journal',
     'authors': ['M. Kurnosov', 'A. Paznikov'],
     'title': 'Heuristic Algorithms of Mapping MPI-programs onto Multicluster Computer and GRID systems',
     'container': 'Numerical Methods and Programming',
     'number': '14',
     'pages': '1-10',
     'year': 2013,
     'ru': True},
    # Kurnosov M., Paznikov A. Decentralized Scheduling Algorithms of Geographically-distributed Computer Systems // Vestnik TSU. 2012. - No. 1 (18). - pp. 133-143 (in Russian).
    {'src': 'Kurnosov M., Paznikov A. Decentralized Scheduling Algorithms of Geographically-distributed Computer Systems '
            '// Vestnik TSU. 2012. - No. 1 (18). - pp. 133-143 (in Russian).',
     'type': 'journal',
     'authors': ['M. Kurnosov', 'A. Paznikov'],
     'title': 'Decentralized Scheduling Algorithms of Geographically-distributed Computer Systems',
     'container': 'Vestnik TSU',
     'number': '1 (18)',
     'pages': '133-143',
     'year': 2012,
     'ru': True},
    # Kurnosov M., Paznikov A. Modelling of Decentralized Algorithms for Scheduling Jobs in Grid Systems // Problemy Informatiki. 2012. - No. 2. - pp. 45-54 (in Russian).
    {'src': 'Kurnosov M., Paznikov A. Modelling of Decentralized Algorithms for Scheduling Jobs in Grid Systems // '
            'Problemy Informatiki. 2012. - No. 2. - pp. 45-54 (in Russian).',
     'type': 'journal',
     'authors': ['M. Kurnosov', 'A. Paznikov'],
     'title': 'Modelling of Decentralized Algorithms for Scheduling Jobs in Grid Systems',
     'container': 'Problemy Informatiki',
     'number': '2',
     'pages': '45-54',
     'year': 2012,
     'ru': True},
    # Khoroshevsky V., Kurnosov M., Mamoilenko S., Pavsky K., Efimov A., Paznikov A., Perishkova E. Scalable Software Tools for Parallel Multiprogramming in Distributed Computer Systems // Vestnik SibSUTIS. - 2011. - No. 4. - pp. 3-18 (in Russian).
    {'src': 'Khoroshevsky V., Kurnosov M., Mamoilenko S., Pavsky K., Efimov A., Paznikov A., Perishkova E. Scalable '
            'Software Tools for Parallel Multiprogramming in Distributed Computer Systems // Vestnik SibSUTIS. - 2011. - '
            'No. 4. - pp. 3-18 (in Russian).',
     'type': 'journal',
     'authors': ['V. Khoroshevsky',
                 'M. Kurnosov',
                 'S. Mamoilenko',
                 'K. Pavsky',
                 'A. Efimov',
                 'A. Paznikov',
                 'E. Perishkova'],
     'title': 'Scalable Software Tools for Parallel Multiprogramming in Distributed Computer Systems',
     'container': 'Vestnik SibSUTIS',
     'number': '4',
     'pages': '3-18',
     'year': 2011,
     'ru': True},
    # Kurnosov M., Paznikov A. Algorithms and Software Tools for Decentralized Scheduling of MPI Programs in Multicluster Computer Systems // Vestnik TSU. - 2011. - No. 3 (16). - pp. 78-85 (in Russian).
    {'src': 'Kurnosov M., Paznikov A. Algorithms and Software Tools for Decentralized Scheduling of MPI Programs in '
            'Multicluster Computer Systems // Vestnik TSU. - 2011. - No. 3 (16). - pp. 78-85 (in Russian).',
     'type': 'journal',
     'authors': ['M. Kurnosov', 'A. Paznikov'],
     'title': 'Algorithms and Software Tools for Decentralized Scheduling of MPI Programs in Multicluster Computer '
              'Systems',
     'container': 'Vestnik TSU',
     'number': '3 (16)',
     'pages': '78-85',
     'year': 2011,
     'ru': True},
    # KurnosovM., Paznikov A. Decentralized Service of Parallel Task Streams in Geographically-distributed Computer Systems // Vestnik SibSUTIS. - 2010. - No. 2 (10). - pp. 79-86 (in Russian).
    {'src': 'KurnosovM., Paznikov A. Decentralized Service of Parallel Task Streams in Geographically-distributed '
            'Computer Systems // Vestnik SibSUTIS. - 2010. - No. 2 (10). - pp. 79-86 (in Russian).',
     'type': 'journal',
     'authors': ['M. Kurnosov', 'A. Paznikov'],
     'title': 'Decentralized Service of Parallel Task Streams in Geographically-distributed Computer Systems',
     'container': 'Vestnik SibSUTIS',
     'number': '2 (10)',
     'pages': '79-86',
     'year': 2010,
     'ru': True},
    # Paznikov, A.A., 2025. Towards Efficient Collectives for MPI Remote Memory Access (preprint).
    {'src': 'Paznikov, A.A., 2025. Towards Efficient Collectives for MPI Remote Memory Access (preprint).',
     'type': 'preprint',
     'authors': ['A. A. Paznikov'],
     'title': 'Towards Efficient Collectives for MPI Remote Memory Access',
     'year': 2025},
    # Paznikov, A.A. and Kurnosov, M.G., 2024. MPI task mapping for multi-cluster HPC systems. In E3S Web of Conferences (Vol. 548, p. 03006). EDP Sciences.
    {'src': 'Paznikov, A.A. and Kurnosov, M.G., 2024. MPI task mapping for multi-cluster HPC systems. In E3S Web of '
            'Conferences (Vol. 548, p. 03006). EDP Sciences.',
     'type': 'conference',
     'authors': ['A. A. Paznikov', 'M. G. Kurnosov'],
     'title': 'MPI task mapping for multi-cluster HPC systems',
     'container': 'E3S Web of Conferences',
     'proc': False,
     'volume': '548',
     'article': '03006',
     'publisher': 'EDP Sciences',
     'year': 2024,
     'doi': '10.1051/e3sconf/202454803006'},
    # Paznikov, A.A., Burachenko, A.V. and Abuelsoud, M.M., 2024. Decentralized lock-free distributed queue in MPI remote memory access model. In E3S Web of Conferences (Vol. 548, p. 03007). EDP Sciences.
    {'src': 'Paznikov, A.A., Burachenko, A.V. and Abuelsoud, M.M., 2024. Decentralized lock-free distributed queue in '
            'MPI remote memory access model. In E3S Web of Conferences (Vol. 548, p. 03007). EDP Sciences.',
     'type': 'conference',
     'authors': ['A. A. Paznikov', 'A. V. Burachenko', 'M. M. Abuelsoud'],
     'title': 'Decentralized lock-free distributed queue in MPI remote memory access model',
     'container': 'E3S Web of Conferences',
     'proc': False,
     'volume': '548',
     'article': '03007',
     'publisher': 'EDP Sciences',
     'year': 2024,
     'doi': '10.1051/e3sconf/202454803007'},
    # Kholod I., Rukavitsyn A., Paznikov A., Gorlatch S. Parallelization of the self-organized maps algorithm for federated learning on distributed sources // The Journal of Supercomputing. – 2021. – V. 77. – №. 6. – P. 6197-6213.
    {'src': 'Kholod I., Rukavitsyn A., Paznikov A., Gorlatch S. Parallelization of the self-organized maps algorithm for '
            'federated learning on distributed sources // The Journal of Supercomputing. – 2021. – V. 77. – №. 6. – P. '
            '6197-6213.',
     'type': 'journal',
     'authors': ['I. Kholod', 'A. Rukavitsyn', 'A. Paznikov', 'S. Gorlatch'],
     'title': 'Parallelization of the self-organized maps algorithm for federated learning on distributed sources',
     'container': 'The Journal of Supercomputing',
     'volume': '77',
     'number': '6',
     'pages': '6197-6213',
     'year': 2021,
     'doi': '10.1007/s11227-020-03509-2'},
    # Mohammed O. T., Heidari M. S., Paznikov A. A. Optimizing regular computations based on neural networks and Graph Traversal // Procedia Computer Science. – 2021. – V. 186. – P. 337-343.
    {'src': 'Mohammed O. T., Heidari M. S., Paznikov A. A. Optimizing regular computations based on neural networks and '
            'Graph Traversal // Procedia Computer Science. – 2021. – V. 186. – P. 337-343.',
     'type': 'journal',
     'authors': ['O. T. Mohammed', 'M. S. Heidari', 'A. A. Paznikov'],
     'title': 'Optimizing regular computations based on neural networks and Graph Traversal',
     'container': 'Procedia Computer Science',
     'volume': '186',
     'pages': '337-343',
     'year': 2021,
     'doi': '10.1016/j.procs.2021.04.221'},
    # Paznikov A. A., Kupriyanov M. S. Adaptive MPI collective operations based on evaluations in LogP model // Procedia Computer Science. – 2021. – V. 186. – P. 323-330.
    {'src': 'Paznikov A. A., Kupriyanov M. S. Adaptive MPI collective operations based on evaluations in LogP model // '
            'Procedia Computer Science. – 2021. – V. 186. – P. 323-330.',
     'type': 'journal',
     'authors': ['A. A. Paznikov', 'M. S. Kupriyanov'],
     'title': 'Adaptive MPI collective operations based on evaluations in LogP model',
     'container': 'Procedia Computer Science',
     'volume': '186',
     'pages': '323-330',
     'year': 2021,
     'doi': '10.1016/j.procs.2021.04.208'},
    # Mohammed O. T., Heidari M. S., Paznikov A. A. Mathematical Computations Based on a Pre-trained AI Model and Graph Traversal // 2020 9th Mediterranean Conf. on Embedded Computing (MECO). – IEEE, 2020. – P. 1-4.
    {'src': 'Mohammed O. T., Heidari M. S., Paznikov A. A. Mathematical Computations Based on a Pre-trained AI Model and '
            'Graph Traversal // 2020 9th Mediterranean Conf. on Embedded Computing (MECO). – IEEE, 2020. – P. 1-4.',
     'type': 'conference',
     'authors': ['O. T. Mohammed', 'M. S. Heidari', 'A. A. Paznikov'],
     'title': 'Mathematical Computations Based on a Pre-trained AI Model and Graph Traversal',
     'container': '2020 9th Mediterranean Conference on Embedded Computing (MECO)',
     'pages': '1-4',
     'publisher': 'IEEE',
     'year': 2020,
     'doi': '10.1109/meco49872.2020.9134081'},
    # Paznikov A. A., Gurin A. V., Kupriyanov M. S. Implementation in Actor Model of Leaderless Decentralized Atomic Broadcast // 2020 9th Mediterranean Conf. on Embedded Computing (MECO). – IEEE, 2020. – P. 1-4.
    {'src': 'Paznikov A. A., Gurin A. V., Kupriyanov M. S. Implementation in Actor Model of Leaderless Decentralized '
            'Atomic Broadcast // 2020 9th Mediterranean Conf. on Embedded Computing (MECO). – IEEE, 2020. – P. 1-4.',
     'type': 'conference',
     'authors': ['A. A. Paznikov', 'A. V. Gurin', 'M. S. Kupriyanov'],
     'title': 'Implementation in Actor Model of Leaderless Decentralized Atomic Broadcast',
     'container': '2020 9th Mediterranean Conference on Embedded Computing (MECO)',
     'pages': '1-4',
     'publisher': 'IEEE',
     'year': 2020,
     'doi': '10.1109/meco49872.2020.9134220'},
    # Anenkov A. D., Paznikov A. A., Kupriyanov M. S. Scalable Concurrent Pools Based on Diffracting Trees // XXIII Int. Conf. on Soft Computing and Measurements (SCM). – IEEE, 2020. – P. 62-65.
    {'src': 'Anenkov A. D., Paznikov A. A., Kupriyanov M. S. Scalable Concurrent Pools Based on Diffracting Trees // '
            'XXIII Int. Conf. on Soft Computing and Measurements (SCM). – IEEE, 2020. – P. 62-65.',
     'type': 'conference',
     'authors': ['A. D. Anenkov', 'A. A. Paznikov', 'M. S. Kupriyanov'],
     'title': 'Scalable Concurrent Pools Based on Diffracting Trees',
     'container': 'XXIII International Conference on Soft Computing and Measurements (SCM)',
     'pages': '62-65',
     'publisher': 'IEEE',
     'year': 2020,
     'doi': '10.1109/scm50615.2020.9198793'},
    # Mohammed O. T. Heidari M. S., Paznikov A. A., Kupriyanov M. S. Towards Optimization of Big Numbers Computation through an AI Pre-trained Model and Graph Traversal // 2020 XXIII International Conference on Soft Computing and Measurements (SCM). – IEEE, 2020. – P. 153-156.
    {'src': 'Mohammed O. T. Heidari M. S., Paznikov A. A., Kupriyanov M. S. Towards Optimization of Big Numbers '
            'Computation through an AI Pre-trained Model and Graph Traversal // 2020 XXIII International Conference on '
            'Soft Computing and Measurements (SCM). – IEEE, 2020. – P. 153-156.',
     'type': 'conference',
     'authors': ['O. T. Mohammed', 'M. S. Heidari', 'A. A. Paznikov', 'M. S. Kupriyanov'],
     'title': 'Towards Optimization of Big Numbers Computation through an AI Pre-trained Model and Graph Traversal',
     'container': '2020 XXIII International Conference on Soft Computing and Measurements (SCM)',
     'pages': '153-156',
     'publisher': 'IEEE',
     'year': 2020,
     'doi': '10.1109/scm50615.2020.9198759'},
    # Goncharenko E.A., Paznikov A.A., Tabakov A.V. Evaluating the performance of atomic operations on modern multicore systems // Journal of Physics: Conference Series, 2019 – V. 1399. – pp. 1-8.
    {'src': 'Goncharenko E.A., Paznikov A.A., Tabakov A.V. Evaluating the performance of atomic operations on modern '
            'multicore systems // Journal of Physics: Conference Series, 2019 – V. 1399. – pp. 1-8.',
     'type': 'journal',
     'authors': ['E. A. Goncharenko', 'A. A. Paznikov', 'A. V. Tabakov'],
     'title': 'Evaluating the performance of atomic operations on modern multicore systems',
     'container': 'Journal of Physics: Conference Series',
     'volume': '1399',
     'pages': '1-8',
     'year': 2019,
     'doi': '10.1088/1742-6596/1399/3/033107'},
    # Tabakov A.V., Paznikov A.A. Using relaxed concurrent data structures for contention minimization in multithreaded MPI programs // Journal of Physics: Conference Series, 2019 – V. 1399. – pp. 1-5.
    {'src': 'Tabakov A.V., Paznikov A.A. Using relaxed concurrent data structures for contention minimization in '
            'multithreaded MPI programs // Journal of Physics: Conference Series, 2019 – V. 1399. – pp. 1-5.',
     'type': 'journal',
     'authors': ['A. V. Tabakov', 'A. A. Paznikov'],
     'title': 'Using relaxed concurrent data structures for contention minimization in multithreaded MPI programs',
     'container': 'Journal of Physics: Conference Series',
     'volume': '1399',
     'pages': '1-5',
     'year': 2019,
     'doi': '10.1088/1742-6596/1399/3/033037'},
    # Paznikov A.A., Smirnov V.A., Omelnichenko A.R. Towards Efficient Implementation of Concurrent Hash Tables and Search Trees Based on Software Transactional Memory // Int. Multi-Conf. on Industrial Engineering and Modern Technologies, 2019. – pp. 1-5.
    {'src': 'Paznikov A.A., Smirnov V.A., Omelnichenko A.R. Towards Efficient Implementation of Concurrent Hash Tables '
            'and Search Trees Based on Software Transactional Memory // Int. Multi-Conf. on Industrial Engineering and '
            'Modern Technologies, 2019. – pp. 1-5.',
     'type': 'conference',
     'authors': ['A. A. Paznikov', 'V. A. Smirnov', 'A. R. Omelnichenko'],
     'title': 'Towards Efficient Implementation of Concurrent Hash Tables and Search Trees Based on Software '
              'Transactional Memory',
     'container': 'International Multi-Conference on Industrial Engineering and Modern Technologies',
     'pages': '1-5',
     'year': 2019,
     'doi': '10.1109/fareastcon.2019.8934131'},
    # PaznikovA., Anenkov A. Implementation and Analysis of Distributed Relaxed Concurrent Queues in Remote Memory Access Model // 13th Int. Symposium “Intelligent Systems – 2018” (INTELS’18). Procedia Computer Science, 2019. – Vol. 150. – pp. 654-662.
    {'src': 'PaznikovA., Anenkov A. Implementation and Analysis of Distributed Relaxed Concurrent Queues in Remote '
            'Memory Access Model // 13th Int. Symposium “Intelligent Systems – 2018” (INTELS’18). Procedia Computer '
            'Science, 2019. – Vol. 150. – pp. 654-662.',
     'type': 'conference',
     'authors': ['A. Paznikov', 'A. Anenkov'],
     'title': 'Implementation and Analysis of Distributed Relaxed Concurrent Queues in Remote Memory Access Model',
     'container': '13th International Symposium “Intelligent Systems – 2018” (INTELS’18)',
     'series': 'Procedia Computer Science',
     'volume': '150',
     'pages': '654-662',
     'year': 2019,
     'doi': '10.1016/j.procs.2019.02.101'},
    # Tabakov A., Paznikov A. Algorithms for Optimization of Relaxed Concurrent Priority Queues in Multicore Systems // Int. Conf. of Russian Young Researchers in Electrical and Electronic Engineering (EIConRus), 2019. – P. 360-365
    {'src': 'Tabakov A., Paznikov A. Algorithms for Optimization of Relaxed Concurrent Priority Queues in Multicore '
            'Systems // Int. Conf. of Russian Young Researchers in Electrical and Electronic Engineering (EIConRus), '
            '2019. – P. 360-365',
     'type': 'conference',
     'authors': ['A. Tabakov', 'A. Paznikov'],
     'title': 'Algorithms for Optimization of Relaxed Concurrent Priority Queues in Multicore Systems',
     'container': 'International Conference of Russian Young Researchers in Electrical and Electronic Engineering '
                  '(EIConRus)',
     'pages': '360-365',
     'year': 2019,
     'doi': '10.1109/eiconrus.2019.8657105'},
    # Goncharenko E. A., Paznikov A. A. Analysis of the Influence of Cache Coherence Mechanism Performance on Atomic Operations in Multicore Computing Systems // XXII Int. Conf. on Soft Computing and Measurements (SCM). – 2019. – P. 111-114.
    {'src': 'Goncharenko E. A., Paznikov A. A. Analysis of the Influence of Cache Coherence Mechanism Performance on '
            'Atomic Operations in Multicore Computing Systems // XXII Int. Conf. on Soft Computing and Measurements '
            '(SCM). – 2019. – P. 111-114.',
     'type': 'conference',
     'authors': ['E. A. Goncharenko', 'A. A. Paznikov'],
     'title': 'Analysis of the Influence of Cache Coherence Mechanism Performance on Atomic Operations in Multicore '
              'Computing Systems',
     'container': 'XXII International Conference on Soft Computing and Measurements (SCM)',
     'pages': '111-114',
     'year': 2019,
     'doi': '10.1109/scm.2019.8903720'},
    # Tabakov A. V., Paznikov A. A. Modelling of Parallel Threads Synchronization in Hybrid MPI+ Threads Programs // XXII Int. Conf. on Soft Computing and Measurements (SCM). – 2019. – P. 197-199.
    {'src': 'Tabakov A. V., Paznikov A. A. Modelling of Parallel Threads Synchronization in Hybrid MPI+ Threads Programs '
            '// XXII Int. Conf. on Soft Computing and Measurements (SCM). – 2019. – P. 197-199.',
     'type': 'conference',
     'authors': ['A. V. Tabakov', 'A. A. Paznikov'],
     'title': 'Modelling of Parallel Threads Synchronization in Hybrid MPI+ Threads Programs',
     'container': 'XXII International Conference on Soft Computing and Measurements (SCM)',
     'pages': '197-199',
     'year': 2019,
     'doi': '10.1109/scm.2019.8903806'},
    # Anenkov A., Paznikov A., Kurnosov M. Algorithms for access localization to objects of scalable concurrent pools based on diffracting trees in multicore computer systems // 14th Int. scientific-technical conf. on Actual Problems of Electronic Instrument Engineering (APEIE-2018), 2018. – Vol. 1, Part 4. – pp. 374-380.
    {'src': 'Anenkov A., Paznikov A., Kurnosov M. Algorithms for access localization to objects of scalable concurrent '
            'pools based on diffracting trees in multicore computer systems // 14th Int. scientific-technical conf. on '
            'Actual Problems of Electronic Instrument Engineering (APEIE-2018), 2018. – Vol. 1, Part 4. – pp. 374-380.',
     'type': 'conference',
     'authors': ['A. Anenkov', 'A. Paznikov', 'M. Kurnosov'],
     'title': 'Algorithms for access localization to objects of scalable concurrent pools based on diffracting trees in '
              'multicore computer systems',
     'container': '14th International Scientific-Technical Conference on Actual Problems of Electronic Instrument '
                  'Engineering (APEIE-2018)',
     'volume': '1',
     'part': '4',
     'pages': '374-380',
     'year': 2018,
     'doi': '10.1109/apeie.2018.8545197'},
    # Pavskiy V., Pavskiy K., Paznikov A. Mathematical models and calculation of reliability indices of scalable distributed computer systems under full restoration // 14th Int. scientific-technical conf. on Actual Problems of Electronic Instrument Engineering (APEIE2018), 2018. – Vol. 1, Part 4. – pp. 502-505.
    {'src': 'Pavskiy V., Pavskiy K., Paznikov A. Mathematical models and calculation of reliability indices of scalable '
            'distributed computer systems under full restoration // 14th Int. scientific-technical conf. on Actual '
            'Problems of Electronic Instrument Engineering (APEIE2018), 2018. – Vol. 1, Part 4. – pp. 502-505.',
     'type': 'conference',
     'authors': ['V. Pavskiy', 'K. Pavskiy', 'A. Paznikov'],
     'title': 'Mathematical models and calculation of reliability indices of scalable distributed computer systems under '
              'full restoration',
     'container': '14th International Scientific-Technical Conference on Actual Problems of Electronic Instrument '
                  'Engineering (APEIE2018)',
     'volume': '1',
     'part': '4',
     'pages': '502-505',
     'year': 2018,
     'doi': '10.1109/apeie.2018.8546173'},
    # Zharikov V., PaznikovA., Pavsky K., Pavsky V. Adaptive Barrier Algorithm in MPI Based on Analytical Evaluations for Communication Time in the LogP Model of Parallel Computation // Int. Multi-conf. on Industrial Engineering and Modern Technologies (Far East Con-2018), 2018. – pp. 1-5.
    {'src': 'Zharikov V., PaznikovA., Pavsky K., Pavsky V. Adaptive Barrier Algorithm in MPI Based on Analytical '
            'Evaluations for Communication Time in the LogP Model of Parallel Computation // Int. Multi-conf. on '
            'Industrial Engineering and Modern Technologies (Far East Con-2018), 2018. – pp. 1-5.',
     'type': 'conference',
     'authors': ['V. Zharikov', 'A. Paznikov', 'K. Pavsky', 'V. Pavsky'],
     'title': 'Adaptive Barrier Algorithm in MPI Based on Analytical Evaluations for Communication Time in the LogP '
              'Model of Parallel Computation',
     'container': 'International Multi-Conference on Industrial Engineering and Modern Technologies (Far East Con-2018)',
     'pages': '1-5',
     'year': 2018,
     'doi': '10.1109/fareastcon.2018.8602527'},
    # Paznikov A., Pavsky K., Pavsky V., Kupriyanov M. Simulation of the algorithms for optimization of remote core locking method for multicore computer systems // II Int. Conf. on Control in Technical Systems (CTS), 2017. – pp. 51-54.
    {'src': 'Paznikov A., Pavsky K., Pavsky V., Kupriyanov M. Simulation of the algorithms for optimization of remote '
            'core locking method for multicore computer systems // II Int. Conf. on Control in Technical Systems (CTS), '
            '2017. – pp. 51-54.',
     'type': 'conference',
     'authors': ['A. Paznikov', 'K. Pavsky', 'V. Pavsky', 'M. Kupriyanov'],
     'title': 'Simulation of the algorithms for optimization of remote core locking method for multicore computer '
              'systems',
     'container': 'II International Conference on Control in Technical Systems (CTS)',
     'pages': '51-54',
     'year': 2017,
     'doi': '10.1109/ctsys.2017.8109486'},
    # Paznikov A., Kurnosov M., Kupriyanov M. Algorithms of collective operations for distributed arrays in partitioned global address space // II Int. Conf. on Control in Technical Systems (CTS), 2017. – pp. 5-8.
    {'src': 'Paznikov A., Kurnosov M., Kupriyanov M. Algorithms of collective operations for distributed arrays in '
            'partitioned global address space // II Int. Conf. on Control in Technical Systems (CTS), 2017. – pp. 5-8.',
     'type': 'conference',
     'authors': ['A. Paznikov', 'M. Kurnosov', 'M. Kupriyanov'],
     'title': 'Algorithms of collective operations for distributed arrays in partitioned global address space',
     'container': 'II International Conference on Control in Technical Systems (CTS)',
     'pages': '5-8',
     'year': 2017,
     'doi': '10.1109/ctsys.2017.8109473'},
    # Paznikov A. Optimization of Thread Affinity and Memory Affinity for Remote Core Locking Synchronization in Multithreaded Programs for Multicore Computer Systems // Vibroengineering Procedia. – 2017. – Vol. 12. – pp. 213-218.
    {'src': 'Paznikov A. Optimization of Thread Affinity and Memory Affinity for Remote Core Locking Synchronization in '
            'Multithreaded Programs for Multicore Computer Systems // Vibroengineering Procedia. – 2017. – Vol. 12. – '
            'pp. 213-218.',
     'type': 'journal',
     'authors': ['A. Paznikov'],
     'title': 'Optimization of Thread Affinity and Memory Affinity for Remote Core Locking Synchronization in '
              'Multithreaded Programs for Multicore Computer Systems',
     'container': 'Vibroengineering Procedia',
     'volume': '12',
     'pages': '213-218',
     'year': 2017,
     'doi': '10.21595/vp.2017.18689'},
    # Pavsky V., Pavsky K., Paznikov A., Kupriyanov M. Mathematical Models and the Effectiveness of Functioning of Scalable Distributed Computer Systems // XX Int. Conf. on Soft Computing and Measurements (SCM). – 2017. – pp. 496-499.
    {'src': 'Pavsky V., Pavsky K., Paznikov A., Kupriyanov M. Mathematical Models and the Effectiveness of Functioning '
            'of Scalable Distributed Computer Systems // XX Int. Conf. on Soft Computing and Measurements (SCM). – 2017. '
            '– pp. 496-499.',
     'type': 'conference',
     'authors': ['V. Pavsky', 'K. Pavsky', 'A. Paznikov', 'M. Kupriyanov'],
     'title': 'Mathematical Models and the Effectiveness of Functioning of Scalable Distributed Computer Systems',
     'container': 'XX International Conference on Soft Computing and Measurements (SCM)',
     'pages': '496-499',
     'year': 2017,
     'doi': '10.1109/scm.2017.7970628'},
    # Paznikov A. Optimization of Remote Core Locking Synchronization in Multithreaded Programs for Multicore Computer Systems // Proc. of the 2nd Russian-Pacific Conference on Computer Technology and Applications, 2017 (accepted for publication).
    {'src': 'Paznikov A. Optimization of Remote Core Locking Synchronization in Multithreaded Programs for Multicore '
            'Computer Systems // Proc. of the 2nd Russian-Pacific Conference on Computer Technology and Applications, '
            '2017 (accepted for publication).',
     'type': 'conference',
     'authors': ['A. Paznikov'],
     'title': 'Optimization of Remote Core Locking Synchronization in Multithreaded Programs for Multicore Computer '
              'Systems',
     'container': '2nd Russian-Pacific Conference on Computer Technology and Applications',
     'year': 2017,
     'status': 'accepted for publication'},
    # Paznikov A. Optimization of Remote Core Locking synchronization // XI Int. Conf. on Computer-aided Technologies in Applied Mathematics. - 2016. - pp. 80-81 (in Russian).
    {'src': 'Paznikov A. Optimization of Remote Core Locking synchronization // XI Int. Conf. on Computer-aided '
            'Technologies in Applied Mathematics. - 2016. - pp. 80-81 (in Russian).',
     'type': 'conference',
     'authors': ['A. Paznikov'],
     'title': 'Optimization of Remote Core Locking synchronization',
     'container': 'XI International Conference on Computer-aided Technologies in Applied Mathematics',
     'pages': '80-81',
     'year': 2016,
     'ru': True},
    # Kulagin I., Paznikov A., Kurnosov M. Heuristic Algorithms for Optimizing Array Operations in Parallel PGAS-programs // 13th Int. Conf. ”Parallel Computing Technologies” (PaCT-2015). - 2015. - Lecture Notes in Computer Science (LNCS), Vol. 9251. - pp. 405-409.
    {'src': 'Kulagin I., Paznikov A., Kurnosov M. Heuristic Algorithms for Optimizing Array Operations in Parallel '
            'PGAS-programs // 13th Int. Conf. ”Parallel Computing Technologies” (PaCT-2015). - 2015. - Lecture Notes in '
            'Computer Science (LNCS), Vol. 9251. - pp. 405-409.',
     'type': 'conference',
     'authors': ['I. Kulagin', 'A. Paznikov', 'M. Kurnosov'],
     'title': 'Heuristic Algorithms for Optimizing Array Operations in Parallel PGAS-programs',
     'container': '13th International Conference “Parallel Computing Technologies” (PaCT-2015)',
     'series': 'Lecture Notes in Computer Science',
     'volume': '9251',
     'pages': '405-409',
     'year': 2015,
     'doi': '10.1007/978-3-319-21909-7_39'},
    # Paznikov A. Efficiency Analysis Tools for Cray Chapel programs // Proc. of the X Russian Conf. ”New Information Technologies of Complex Structures Research”. - 2014. - pp. 10-11 (in Russian).
    {'src': 'Paznikov A. Efficiency Analysis Tools for Cray Chapel programs // Proc. of the X Russian Conf. ”New '
            'Information Technologies of Complex Structures Research”. - 2014. - pp. 10-11 (in Russian).',
     'type': 'conference',
     'authors': ['A. Paznikov'],
     'title': 'Efficiency Analysis Tools for Cray Chapel programs',
     'container': 'X Russian Conference “New Information Technologies of Complex Structures Research”',
     'pages': '10-11',
     'year': 2014,
     'ru': True},
    # Kurnosov M., Paznikov A. Efficiency analysis of decentralized grid scheduling with job migration and replication // ACM Int. Conf. on Ubiquitous Information Management and Communication (IMCOM/ICUIMC). - 2013. - pp. 1-7.
    {'src': 'Kurnosov M., Paznikov A. Efficiency analysis of decentralized grid scheduling with job migration and '
            'replication // ACM Int. Conf. on Ubiquitous Information Management and Communication (IMCOM/ICUIMC). - '
            '2013. - pp. 1-7.',
     'type': 'conference',
     'authors': ['M. Kurnosov', 'A. Paznikov'],
     'title': 'Efficiency analysis of decentralized grid scheduling with job migration and replication',
     'container': 'ACM International Conference on Ubiquitous Information Management and Communication (IMCOM/ICUIMC)',
     'pages': '1-7',
     'year': 2013,
     'doi': '10.1145/2448556.2448600'},
    # Paznikov A. Block Reduction Algorithm for Cray Chapel language // Int. Conf. of Young Scientists ”Current Problems of Applied Mathematics and Computer Science”. - 2012. - pp. 64 (in Russian).
    {'src': 'Paznikov A. Block Reduction Algorithm for Cray Chapel language // Int. Conf. of Young Scientists ”Current '
            'Problems of Applied Mathematics and Computer Science”. - 2012. - pp. 64 (in Russian).',
     'type': 'conference',
     'authors': ['A. Paznikov'],
     'title': 'Block Reduction Algorithm for Cray Chapel language',
     'container': 'International Conference of Young Scientists “Current Problems of Applied Mathematics and Computer '
                  'Science”',
     'pages': '64',
     'year': 2012,
     'ru': True},
    # Kurnosov M., Paznikov A. Decentralized Resource Management Algorithms in Distributed Grid systems // Int. Conf. ”Mathematical and Informational Technologies” (MIT-2011). - 2011. - pp. 1-6 (in Russian).
    {'src': 'Kurnosov M., Paznikov A. Decentralized Resource Management Algorithms in Distributed Grid systems // Int. '
            'Conf. ”Mathematical and Informational Technologies” (MIT-2011). - 2011. - pp. 1-6 (in Russian).',
     'type': 'conference',
     'authors': ['M. Kurnosov', 'A. Paznikov'],
     'title': 'Decentralized Resource Management Algorithms in Distributed Grid systems',
     'container': 'International Conference “Mathematical and Informational Technologies” (MIT-2011)',
     'pages': '1-6',
     'year': 2011,
     'ru': True},
    # Kurnosov M., Paznikov A. Decentralized Parallel Programs Scheduling in Distributed Computer Systems // IX Int. Conf. ”High Performance Parallel Computations on Cluster Systems”. - 2009. - pp. 260-265 (in Russian).
    {'src': 'Kurnosov M., Paznikov A. Decentralized Parallel Programs Scheduling in Distributed Computer Systems // IX '
            'Int. Conf. ”High Performance Parallel Computations on Cluster Systems”. - 2009. - pp. 260-265 (in Russian).',
     'type': 'conference',
     'authors': ['M. Kurnosov', 'A. Paznikov'],
     'title': 'Decentralized Parallel Programs Scheduling in Distributed Computer Systems',
     'container': 'IX International Conference “High Performance Parallel Computations on Cluster Systems”',
     'pages': '260-265',
     'year': 2009,
     'ru': True},
    # Kurnosov M., Paznikov A. Optimization of MPI Processes Mapping into Computer Cluster // Proc. of the VII Int. Conf. ”High Performance Parallel Computations on Cluster Systems”. - 2007. - pp. 218-225 (in Russian).
    {'src': 'Kurnosov M., Paznikov A. Optimization of MPI Processes Mapping into Computer Cluster // Proc. of the VII '
            'Int. Conf. ”High Performance Parallel Computations on Cluster Systems”. - 2007. - pp. 218-225 (in Russian).',
     'type': 'conference',
     'authors': ['M. Kurnosov', 'A. Paznikov'],
     'title': 'Optimization of MPI Processes Mapping into Computer Cluster',
     'container': 'VII International Conference “High Performance Parallel Computations on Cluster Systems”',
     'pages': '218-225',
     'year': 2007,
     'ru': True},
]
