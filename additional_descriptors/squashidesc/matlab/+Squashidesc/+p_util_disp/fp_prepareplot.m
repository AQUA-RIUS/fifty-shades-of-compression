function plt_data_s = fp_prepareplot( x_v, y_v, desc_s, choice_k )
  
  %% plt_data_s = fp_prepareplot( x_v, y_v, desc_s, choice_k )
  %   
  %   Prepare data for a plot. 
  %   
  %   Author: Rémi Mignot, IRCAM, 2026. 
  %     
  %   This file is part of Squashidesc module, 
  %   supported by the AQUA-RIUS project (ANR-22-CE23-0022).
  %   
  z_v     = rand( size( x_v )); 
  ic_v    = desc_s.plugnum; 

  n_comp  = max( ic_v );
  cmap_m  = hsv( n_comp );   % ou jet(24)
  L_v     = (0.2126*cmap_m(:,1) + 0.7152*cmap_m(:,2) + 0.0722*cmap_m(:,3));
  scale_v = ( min(L_v) /1.1 ./ L_v ).^(1/12);
  cmap_m  = bsxfun( @times, cmap_m, scale_v );  

  mark_kc = { 'o','s','d','^','v' };  % '>','<'
  n_rep   = ceil( n_comp / length(mark_kc) );
  mark_kc = repmat( mark_kc, 1, n_rep ); 
  mark_kc = mark_kc(1:n_comp);

  seed    = 141;
  perm_v  = randperm(bourache.f_srand(seed), n_comp ); 
  mark_kc = mark_kc( perm_v );
  cmap_m  = cmap_m(  perm_v, : );
  
  x_v = fp_correct_vec( x_v ); 
  y_v = fp_correct_vec( y_v ); 
  
  plt_data_s.x_v = x_v; 
  plt_data_s.y_v = y_v; 
  plt_data_s.z_v = z_v; 
  plt_data_s.ic_v = ic_v; 
  plt_data_s.gen_num = desc_s.gen_num; 
  plt_data_s.cmap_m  = cmap_m; 
  plt_data_s.mark_kc = mark_kc; 
  plt_data_s.Filename = desc_s.Filename; 
  plt_data_s.choice_k = choice_k; 
end

function x_v = fp_correct_vec( x_v )
  mini = min( x_v(x_v > -Inf) ); 
  maxi = min( x_v(x_v <  Inf) ); 
  delta = maxi - mini; 
  
  x_v(x_v == -Inf) = mini - delta/4; 
  x_v(x_v ==  Inf) = maxi + delta/4;   
end
  