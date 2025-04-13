import React, { useEffect, useState } from 'react';
import ReactApexChart from 'react-apexcharts';
import api from '../Api.ts'




const FunnelChart = () => {

  let [graphData, setGraphData] = useState([])
  let [categories, setCategoriesData] = useState([])


  useEffect(() => {
    console.log("HERE")

    let cat = []
    let g = []
    api.get_order_status_distribution().then(data => {
      for (let [status, count] of Object.entries(data.data)) {
        cat.push(status);
        g.push(count)
        console.log("status", status, count)

      }
      
      setGraphData(g);
      setCategoriesData(cat);
    })
  }, [])




  const options = {
    series: graphData,
    chart: {
      width: 380,
      type: 'pie',
    },
    labels: categories,
    responsive: [{
      breakpoint: 480,
      options: {
        chart: {
          width: 200
        },
        legend: {
          position: 'bottom'
        }
      }
    }]
  };



  return (
    <div id="chart">
      <ReactApexChart options={options} series={options.series} type="pie" />
    </div>
  );
};

export default FunnelChart;
