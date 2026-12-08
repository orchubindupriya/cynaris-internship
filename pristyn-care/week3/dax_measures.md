\# Week 3 - Day 2: DAX Basics



\*\*Project:\*\* Pristyn Care Health  

\*\*Topic:\*\* DAX Measures and Calculated Columns  

\*\*Tool:\*\* Microsoft Power BI



\## 1. Total Appointments



```dax

Total Appointments =

COUNTROWS(Appointments)

```



\*\*Explanation:\*\* Counts the total number of appointment records.



\## 2. No-Show Appointments Using CALCULATE()



```dax

No Show Appointments =

CALCULATE(

&#x20;   COUNTROWS(Appointments),

&#x20;   Appointments\[no\_show] = 1

)

```



\*\*Explanation:\*\* CALCULATE() changes the filter context and counts only no-show appointments.



\## 3. Year-to-Date (YTD) Appointments



```dax

YTD Appointments =

CALCULATE(

&#x20;   \[Total Appointments],

&#x20;   DATESYTD('Date'\[Date])

)

```



\*\*Explanation:\*\* Calculates total appointments from the beginning of the year up to the selected date.



Note: Requires a Date table connected to the Appointments table.



\## 4. Running Total Using EARLIER()



```dax

Patient Running Total =

COUNTROWS(

&#x20;   FILTER(

&#x20;       Appointments,

&#x20;       Appointments\[PatientID] = EARLIER(Appointments\[PatientID])

&#x20;           \&\&

&#x20;       Appointments\[BookingDate] <= EARLIER(Appointments\[BookingDate])

&#x20;   )

)

```



\*\*Explanation:\*\* Calculates cumulative appointments for each patient based on booking date.



\## 5. Profit Margin Percentage



```dax

Profit Margin % =

DIVIDE(

&#x20;   Sales\[Revenue] - Sales\[Cost],

&#x20;   Sales\[Revenue],

&#x20;   0

) \* 100

```



\*\*Explanation:\*\* Calculates profit margin as a percentage of revenue. DIVIDE() handles division by zero.



Note: This example requires a financial table containing Revenue and Cost columns.



\## 6. Row Context and Filter Context



\*\*Row Context:\*\*

Evaluates a calculation for the current row.



\*\*Filter Context:\*\*

Evaluates a calculation based on applied filters and slicers.



\*\*Context Transition:\*\*

CALCULATE() can convert row context into filter context.



\## 7. Dynamic Running Total Measure



```dax

Running Total Appointments =

CALCULATE(

&#x20;   \[Total Appointments],

&#x20;   FILTER(

&#x20;       ALL('Date'\[Date]),

&#x20;       'Date'\[Date] <= MAX('Date'\[Date])

&#x20;   )

)

```



\*\*Explanation:\*\* Calculates cumulative appointments up to the selected date.



\## Conclusion



DAX is an important formula language in Power BI. Measures help create dynamic calculations, while calculated columns calculate values for individual rows. These concepts are useful for healthcare reporting, appointment analysis, and business dashboards.



\*\*Status:\*\* Week 3 - Day 2 DAX Basics documentation prepared.

