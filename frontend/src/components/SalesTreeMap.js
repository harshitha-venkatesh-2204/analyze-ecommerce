import React, {useEffect, useState}from 'react';
import ReactApexChart from 'react-apexcharts';
import api from '../Api.ts'
const brazilStates = {
  "AC": "Acre",
  "AL": "Alagoas",
  "AP": "Amapá",
  "AM": "Amazonas",
  "BA": "Bahia",
  "CE": "Ceará",
  "DF": "Distrito Federal",
  "ES": "Espírito Santo",
  "GO": "Goiás",
  "MA": "Maranhão",
  "MT": "Mato Grosso",
  "MS": "Mato Grosso do Sul",
  "MG": "Minas Gerais",
  "PA": "Pará",
  "PB": "Paraíba",
  "PR": "Paraná",
  "PE": "Pernambuco",
  "PI": "Piauí",
  "RJ": "Rio de Janeiro",
  "RN": "Rio Grande do Norte",
  "RS": "Rio Grande do Sul",
  "RO": "Rondônia",
  "RR": "Roraima",
  "SC": "Santa Catarina",
  "SP": "São Paulo",
  "SE": "Sergipe",
  "TO": "Tocantins"
};
const SalesTreemap = () => {
  let [salesRegionData, setSalesRegionData] = useState([]);
  console.log("HERE", salesRegionData)
  const options = {
    series: [
      {
        data: salesRegionData
      }
    ],
    legend: {
      show: false
    },
    chart: {
      height: 100,
      type: 'treemap',
      toolbar: {
        show: false // This will hide the toolbar including the download button
      }
    }
  };


  useEffect(() => {
    console.log("INSIDE USEEFFECT")
    api.get_orders_per_state().then(data => {
      console.log();
      const d = data.data.map((x) => ({x:brazilStates[x.state], y:x.num_orders }));
      console.log("d", d)
      setSalesRegionData(d);
      // setSalesRegionData(data.data.map((x) => ({...x, state: brazilStates[x.state]})))
    })
  }, [])

  return (
    <div>
      <ReactApexChart options={options} series={options.series} type="treemap" />
    </div>
  );
};

export default SalesTreemap;
