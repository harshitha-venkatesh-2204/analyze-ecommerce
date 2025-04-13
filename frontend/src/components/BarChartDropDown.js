import React, { useEffect, useState } from 'react';
import { Bar } from 'react-chartjs-2';
import api from '../Api.ts'
import { round, shuffle } from 'lodash';

const datasets = [
  {
    label: 'Dataset 1',
    data: [10, 20, 30, 40, 50],
    backgroundColor: 'rgba(255, 99, 132, 0.8)',
  }
];

const monthTranslate = {
  "January": "1",
  "February": "2",
  "March": "3",
  "April": "4",
  "May": "5",
  "June": "6",
  "July": "7",
  "August": "8",
  "September": "9",
  "October": "10",
  "November": "11",
  "December": "12"
}




const BarChartComponent = () => {
  const [selectedDatasetIndex, setSelectedDatasetIndex] = useState(0);

  let [graphData, setGraphData] = useState([])
  let [graphLabels, setGraphLabels] = useState([])
  let [monthName, setMonthName] = useState("January")

  const loadGraph = (monthVal) => {
    console.log("MONTH VAL", monthVal)
    const monthNumber = monthTranslate[monthVal];
    api.get_top_orders_by_month({ month: monthNumber }).then((response) => {
      const { data } = response;
      const categories = data.map(item => item.product_category_name.split("_").join(" "));
      const salesData = data.map(item => round(item.total_sales));
      setGraphLabels(categories);
      setGraphData(salesData);
      console.log(salesData, "TEST")
    }).catch(error => console.error("Fetching data failed:", error));
  };
  useEffect(() => {

    loadGraph(monthName)
  }, [monthName])

  const data = {
    labels: graphLabels,
    datasets: [{
      label: `Sales for ${monthName}`, data: graphData,
      backgroundColor: shuffle([
        'rgba(255, 99, 132, 0.6)',
      'rgba(255, 159, 64, 0.6)',
      'rgba(255, 205, 86, 0.6)',
      'rgba(75, 192, 192, 0.6)',
      'rgba(54, 162, 235, 0.6)',
      'rgba(153, 102, 255, 0.6)',
      'rgba(201, 203, 207, 0.6)',
        'rgba(255, 0, 0, 0.6)',
        'rgba(0, 255, 0, 0.6)',
        'rgba(0, 0, 255, 0.6)',
        'rgba(255, 255, 0, 0.6)',
        'rgba(255, 0, 255, 0.6)'
      ])
    }],
  };

  const options = {
    scales: {
      x: { type: 'category' },
      y: { beginAtZero: true },
    },

  };

  return (
    <div>
      Selected Month:
      <select
        value={monthName}
        onChange={(e) => setMonthName(e.target.value)}
      >
        {Object.keys(monthTranslate).map((val, index) => (
          <option key={val} value={val}>
            {val}
          </option>
        ))}
      </select>
      <Bar data={data} options={options} />
    </div>
  );
};

export default BarChartComponent;
