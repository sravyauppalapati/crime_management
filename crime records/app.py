import mysql.connector as mys
import tabulate
from flask import Flask, render_template, request

app = Flask(__name__)

# Home route
@app.route("/")
def home():
    return render_template("index.html")

# Manage cases page
@app.route("/managecase")
def manage_case():
    return render_template("managecase.html")


# ------------------- QUERY ROUTES -------------------

@app.route('/result', methods=['POST'])
def result():
    con = mys.connect(host='localhost', user='root', passwd='Gurudev2016$', database='crime_records')
    cur = con.cursor()
    cur.execute("""
        SELECT A.offense_id, A.date, A.time, A.description, A.status, 
               B.offender_id, B.Name, B.Alias, B.Gender, B.Height, B.FoundGuilty, B.BloodGroup
        FROM offender_offense AS O
        JOIN offense A ON O.offense_id = A.offense_id
        JOIN offender B ON O.offender_id = B.offender_id;
    """)
    results = cur.fetchall()
    cur.close()
    con.close()
    return render_template('result.html', results=results)


@app.route('/query12', methods=['GET','POST'])
def query12():
    val = request.form.get('options12')
    con = mys.connect(host='localhost', user='root', passwd='Gurudev2016$', database='crime_records')
    cur = con.cursor()
    cur.execute(f"""
        SELECT offense_id 
        FROM (SELECT COUNT(OfficerID) AS number_of_officers, offense_id FROM officer GROUP BY offense_id) AS a 
        WHERE a.number_of_officers > {val};
    """)
    results = cur.fetchall()
    cur.close()
    con.close()
    return render_template('query12.html', results=results)


@app.route('/query11', methods=['GET','POST'])
def query11():
    val = request.form.get('options11')
    con = mys.connect(host='localhost', user='root', passwd='Gurudev2016$', database='crime_records')
    cur = con.cursor()
    cur.execute(f"""
        SELECT w.witness_id, w.name, w.age, w.gender, o.offense_id, o.description, o.date, cp.case_id, cp.judge
        FROM witness w
        JOIN offense o ON w.offense_id = o.offense_id
        LEFT JOIN court_proceedings cp ON w.case_id = cp.case_id
        WHERE o.status = '{val}' AND (w.supports_prosecution IS NULL OR w.supports_prosecution = 0)
        ORDER BY o.date DESC;
    """)
    results = cur.fetchall()
    cur.close()
    con.close()
    return render_template('query11.html', results=results)


@app.route('/query7', methods=['GET','POST'])
def query7():
    val = request.form.get('options7')
    con = mys.connect(host='localhost', user='root', passwd='Gurudev2016$', database='crime_records')
    cur = con.cursor()
    if val == "ascending":
        cur.execute("""
            SELECT off.offense_id, off.description AS Offense_Description, off.status,
                   o.Name AS Officer_Name, o.Rank AS Officer_Rank, ofd.Name AS Offender_Name
            FROM offense off
            JOIN officer o ON off.offense_id = o.offense_id
            JOIN offender_offense oo ON off.offense_id = oo.offense_id
            JOIN offender ofd ON oo.offender_id = ofd.offender_id
            ORDER BY off.date;
        """)
    else:
        cur.execute("""
            SELECT off.offense_id, off.description AS Offense_Description, off.status,
                   o.Name AS Officer_Name, o.Rank AS Officer_Rank, ofd.Name AS Offender_Name
            FROM offense off
            JOIN officer o ON off.offense_id = o.offense_id
            JOIN offender_offense oo ON off.offense_id = oo.offense_id
            JOIN offender ofd ON oo.offender_id = ofd.offender_id
            ORDER BY off.date DESC;
        """)
    results = cur.fetchall()
    cur.close()
    con.close()
    return render_template('query7.html', results=results)


@app.route('/query6', methods=['GET','POST'])
def query6():
    val = request.form.get('options6')
    con = mys.connect(host='localhost', user='root', passwd='Gurudev2016$', database='crime_records')
    cur = con.cursor()
    cur.execute(f"""
        SELECT offender.Name AS offender_name, offense.description, offense.status
        FROM offender
        JOIN offender_offense ON offender.offender_id = offender_offense.offender_id
        JOIN offense ON offender_offense.offense_id = offense.offense_id
        WHERE offense.status = '{val}';
    """)
    results = cur.fetchall()
    cur.close()
    con.close()
    return render_template('query6.html', results=results)


@app.route('/query5', methods=['GET','POST'])
def query5():
    val = request.form.get('options5')
    con = mys.connect(host='localhost', user='root', passwd='Gurudev2016$', database='crime_records')
    cur = con.cursor()
    cur.execute(f"""
        SELECT offender.Name, COUNT(offender_offense.offense_id) AS offense_count
        FROM offender
        JOIN offender_offense ON offender.offender_id = offender_offense.offender_id
        GROUP BY offender.Name
        HAVING COUNT(offender_offense.offense_id) > {val};
    """)
    results = cur.fetchall()
    cur.close()
    con.close()
    return render_template('query5.html', results=results)


@app.route('/query4', methods=['GET','POST'])
def query4():
    val = request.form.get('options4a')
    val1 = request.form.get('options4b')
    con = mys.connect(host='localhost', user='root', passwd='Gurudev2016$', database='crime_records')
    cur = con.cursor()
    cur.execute(f"""
        SELECT o.offender_id, o.Name, COUNT(DISTINCT off.offense_id) AS night_offenses,
               GROUP_CONCAT(DISTINCT off.description SEPARATOR ' | ') AS crime_details
        FROM offender o
        JOIN offender_offense oo ON o.offender_id = oo.offender_id
        JOIN offense off ON oo.offense_id = off.offense_id
        WHERE HOUR(off.time) BETWEEN {val} AND {val1}
          AND off.status = 'Unsolved'
          AND o.offender_id IN (SELECT offender_id FROM offender_offense GROUP BY offender_id HAVING COUNT(*) > 1)
        GROUP BY o.offender_id, o.Name;
    """)
    results = cur.fetchall()
    cur.close()
    con.close()
    return render_template('query4.html', results=results)


@app.route('/query1', methods=['POST'])
def query1():
    con = mys.connect(host='localhost', user='root', passwd='Gurudev2016$', database='crime_records')
    cursor = con.cursor()
    cursor.execute("""
        SELECT A.offense_id, A.date, A.time, A.description, A.status, 
               B.offender_id, B.Name, B.Alias, B.Gender, B.Height, B.FoundGuilty, B.BloodGroup
        FROM offender_offense AS O
        JOIN offense A ON O.offense_id = A.offense_id
        JOIN offender B ON O.offender_id = B.offender_id;
    """)
    results = cursor.fetchall()
    cursor.close()
    con.close()
    return render_template('query1.html', results=results)


@app.route('/query2', methods=['GET', 'POST'])
def query2():
    case_status = request.form.get('options2')
    con = mys.connect(host='localhost', user='root', passwd='Gurudev2016$', database='crime_records')
    cur = con.cursor()
    if case_status == 'Unsolved':
        query = """
        SELECT off.Name, off.Specialisation,
               COUNT(o.offense_id) AS unsolved_cases
        FROM officer off
        JOIN offense o ON off.offense_id = o.offense_id
        WHERE o.status = 'Unsolved'
        GROUP BY off.Name, off.Specialisation
        ORDER BY unsolved_cases DESC;
        """
    else:
        query = """
        SELECT off.Name, off.Specialisation,
               COUNT(o.offense_id) AS solved_cases
        FROM officer off
        JOIN offense o ON off.offense_id = o.offense_id
        WHERE o.status = 'Solved'
        GROUP BY off.Name, off.Specialisation
        ORDER BY solved_cases DESC;
        """
    cur.execute(query)
    results = cur.fetchall()
    cur.close()
    con.close()
    if case_status == 'Unsolved':
        return render_template('query2_unsolved.html', results=results)
    else:
        return render_template('query2_solved.html', results=results)


@app.route('/query3', methods=['GET', 'POST'])
def query3():
    verdict_status = request.form.get('options3')
    con = mys.connect(host='localhost', user='root', passwd='Gurudev2016$', database='crime_records')
    cur = con.cursor()
    if verdict_status == 'Guilty':
        query = """
        SELECT DISTINCT oo.offender_id, o.Name
        FROM court_proceedings cp
        JOIN offender_offense oo ON cp.offense_id = oo.offense_id
        JOIN offender o ON oo.offender_id = o.offender_id
        WHERE cp.verdict = 1;
        """
    else:
        query = """
        SELECT offender_id, Name 
        FROM offender
        WHERE offender_id NOT IN (
            SELECT DISTINCT oo.offender_id
            FROM court_proceedings cp
            JOIN offender_offense oo ON cp.offense_id = oo.offense_id
            WHERE cp.verdict = 1
        );
        """
    cur.execute(query)
    results = cur.fetchall()
    cur.close()
    con.close()
    if verdict_status == 'Guilty':
        return render_template('query3_guilty.html', results=results)
    else:
        return render_template('query3_notguilty.html', results=results)


@app.route('/query10', methods=['POST'])
def query10():
    query = """
    SELECT 
        o1.offense_id AS case_1,
        o1.description AS case_1_description,
        o2.offense_id AS case_2,
        o2.description AS case_2_description,
        GROUP_CONCAT(DISTINCT ofd.Name) AS common_offenders
    FROM offense o1
    JOIN offender_offense oo1 ON o1.offense_id = oo1.offense_id
    JOIN offender ofd ON oo1.offender_id = ofd.offender_id
    JOIN offender_offense oo2 ON ofd.offender_id = oo2.offender_id
    JOIN offense o2 ON oo2.offense_id = o2.offense_id
    WHERE o1.offense_id < o2.offense_id
    GROUP BY o1.offense_id, o1.description, o2.offense_id, o2.description
    HAVING COUNT(DISTINCT ofd.offender_id) > 0
    ORDER BY case_1;
    """
    con = mys.connect(host='localhost', user='root', passwd='Gurudev2016$', database='crime_records')
    cursor = con.cursor()
    cursor.execute(query)
    results = cursor.fetchall()
    cursor.close()
    con.close()
    return render_template('query10.html', results=results)


@app.route('/query9', methods=['POST'])
def query9():
    query = """
    SELECT 
        cp.prosecutor,
        COUNT(DISTINCT cp.case_id) AS total_cases,
        SUM(CASE WHEN cp.verdict = 1 THEN 1 ELSE 0 END) AS won_cases,
        COUNT(DISTINCT w.witness_id) AS total_witnesses,
        SUM(CASE WHEN w.supports_prosecution = 1 THEN 1 ELSE 0 END) AS supporting_witnesses
    FROM court_proceedings cp
    LEFT JOIN witness w ON cp.case_id = w.case_id
    WHERE cp.verdict IS NOT NULL
    GROUP BY cp.prosecutor
    ORDER BY won_cases DESC;
    """
    con = mys.connect(host='localhost', user='root', passwd='Gurudev2016$', database='crime_records')
    cursor = con.cursor()
    cursor.execute(query)
    results = cursor.fetchall()
    cursor.close()
    con.close()
    return render_template('query9.html', results=results)


@app.route('/query8', methods=['POST'])
def query8():
    query = """
    SELECT 
        o.offender_id,
        o.Name AS Offender_Name,
        off.offense_id,
        off.description AS Offense_Description,
        off.date AS Offense_Date,
        off.status,
        COUNT(w.witness_id) AS Witness_Count,
        (SELECT AVG(witness_count) 
         FROM (SELECT COUNT(witness_id) AS witness_count 
               FROM witness 
               GROUP BY offense_id) AS avg_counts) AS Average_Witness_Count
    FROM offender o
    JOIN offender_offense oo ON o.offender_id = oo.offender_id
    JOIN offense off ON oo.offense_id = off.offense_id
    JOIN witness w ON off.offense_id = w.offense_id
    GROUP BY o.offender_id, o.Name, off.offense_id, off.description, off.date, off.status
    HAVING COUNT(w.witness_id) > (SELECT AVG(witness_count) 
                                 FROM (SELECT COUNT(witness_id) AS witness_count 
                                       FROM witness 
                                       GROUP BY offense_id) AS avg_counts)
    ORDER BY Witness_Count DESC;
    """
    con = mys.connect(host='localhost', user='root', passwd='Gurudev2016$', database='crime_records')
    cursor = con.cursor()
    cursor.execute(query)
    results = cursor.fetchall()
    cursor.close()
    con.close()
    return render_template('query8.html', results=results)


# ------------------- APP RUNNER -------------------
if __name__ == "__main__":
    app.run(debug=True)
