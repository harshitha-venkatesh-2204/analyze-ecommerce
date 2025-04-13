import axios from 'axios';

interface TotalSalesPerCategoryResponse {
    product_category_name: string;
    total_sales: number;
}

interface OrdersPerStateResponse {
    state: string;
    num_orders: number;
}

interface AverageDeliveryDelayPerCategoryResponse {
    product_category_name: string;
    average_delivery_delay: number;
}


class API{

    private API_URL = "http://localhost:5000" 
    constructor(){
    }
    get_total_sales_per_category({all=false}:any={}){
        let params = {}
        if(all){
            params["all"] = true
        }
        return axios.get<TotalSalesPerCategoryResponse[]>(`${this.API_URL}/total_sales_per_category`, {params})
    }

    get_orders_per_state(){
        return axios.get<OrdersPerStateResponse[]>(`${this.API_URL}/orders_per_state`)
    }

    get_average_delivery_delay_per_category(){
        return axios.get<AverageDeliveryDelayPerCategoryResponse[]>(`${this.API_URL}/average_delivery_delay_per_category`);
    }
    get_orders_by_month({order_status=null}:any = {}){
        let params = {};
        if(order_status){
            params["order_status"] = order_status;
        }
        return axios.get<any[]>(`${this.API_URL}/orders_by_month`, {params});
    }

    get_orders_by_year(){
        return axios.get<any[]>(`${this.API_URL}/order_status_distribution`)
    }

    get_order_status_distribution(){
        return axios.get<any[]>(`${this.API_URL}/order_status_dist_mgdb`)
    }


    get_top_orders_by_month({month=null}:any = {}){
        let params = {};
        console.log("API", month)
        if(month){
            params["month"] = month
        }
        return axios.get<any[]>(`${this.API_URL}/top_sales_by_month`, {params})
        
    }

    get_popularity_stats(){
        return axios.get<any[]>(`${this.API_URL}/popularity`)

    }

}
const api = new API();

export default api
